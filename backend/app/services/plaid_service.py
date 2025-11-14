"""
Plaid Integration Service
Full integration with Plaid API for banking data
"""
from flask import current_app
try:
    from plaid import ApiClient, Configuration
    from plaid.api import plaid_api
    from plaid.model.link_token_create_request import LinkTokenCreateRequest
    from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
    from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
    from plaid.model.accounts_balance_get_request import AccountsBalanceGetRequest
    from plaid.model.transactions_sync_request import TransactionsSyncRequest
    from plaid.model.accounts_get_request import AccountsGetRequest
    from plaid.model.auth_get_request import AuthGetRequest
    from plaid.model.country_code import CountryCode
    from plaid.model.products import Products
    PLAID_AVAILABLE = True
except ImportError:
    PLAID_AVAILABLE = False

from datetime import datetime, timedelta
import logging

from ..models import db, PlaidItem, PlaidAccount, PlaidTransaction, CreditAccount

logger = logging.getLogger(__name__)


class PlaidService:
    """Plaid API service"""

    def __init__(self):
        """Initialize Plaid client"""
        self.enabled = current_app.config.get('PLAID_ENABLED', False) and PLAID_AVAILABLE

        if self.enabled and PLAID_AVAILABLE:
            configuration = Configuration(
                host=self._get_plaid_host(),
                api_key={
                    'clientId': current_app.config['PLAID_CLIENT_ID'],
                    'secret': current_app.config['PLAID_SECRET'],
                }
            )
            api_client = ApiClient(configuration)
            self.client = plaid_api.PlaidApi(api_client)
        else:
            self.client = None
            if not PLAID_AVAILABLE:
                logger.info("Plaid library not installed")
            else:
                logger.info("Plaid integration is disabled")

    def _get_plaid_host(self):
        """Get Plaid API host based on environment"""
        env = current_app.config.get('PLAID_ENV', 'sandbox')
        hosts = {
            'sandbox': 'https://sandbox.plaid.com',
            'development': 'https://development.plaid.com',
            'production': 'https://production.plaid.com'
        }
        return hosts.get(env, 'https://sandbox.plaid.com')

    def create_link_token(self, user_id, user_email):
        """
        Create a Link token for Plaid Link flow

        Args:
            user_id: User ID
            user_email: User email

        Returns:
            dict: Link token response
        """
        if not self.enabled:
            return {'error': 'Plaid is not enabled'}, 400

        try:
            request = LinkTokenCreateRequest(
                products=[Products('auth'), Products('transactions')],
                client_name='Financial Dashboard',
                country_codes=[CountryCode('US')],
                language='en',
                webhook=current_app.config.get('PLAID_WEBHOOK_URL', ''),
                user=LinkTokenCreateRequestUser(
                    client_user_id=str(user_id)
                ),
                redirect_uri=current_app.config.get('PLAID_REDIRECT_URI')
            )

            response = self.client.link_token_create(request)
            return {
                'link_token': response['link_token'],
                'expiration': response['expiration']
            }, 200

        except Exception as e:
            logger.error(f"Failed to create link token: {str(e)}")
            return {'error': str(e)}, 500

    def exchange_public_token(self, user_id, public_token, institution_id=None, institution_name=None):
        """
        Exchange public token for access token

        Args:
            user_id: User ID
            public_token: Public token from Plaid Link
            institution_id: Institution ID
            institution_name: Institution name

        Returns:
            tuple: (plaid_item, error)
        """
        if not self.enabled:
            return None, 'Plaid is not enabled'

        try:
            # Exchange token
            request = ItemPublicTokenExchangeRequest(
                public_token=public_token
            )
            response = self.client.item_public_token_exchange(request)

            access_token = response['access_token']
            item_id = response['item_id']

            # Save to database
            plaid_item = PlaidItem(
                user_id=user_id,
                item_id=item_id,
                access_token=access_token,
                institution_id=institution_id,
                institution_name=institution_name,
                status='active',
                last_successful_update=datetime.now()
            )

            db.session.add(plaid_item)
            db.session.commit()

            # Fetch accounts immediately
            self.sync_accounts(plaid_item.id)

            return plaid_item, None

        except Exception as e:
            logger.error(f"Failed to exchange token: {str(e)}")
            return None, str(e)

    def sync_accounts(self, plaid_item_id):
        """
        Sync accounts for a Plaid item

        Args:
            plaid_item_id: PlaidItem ID

        Returns:
            tuple: (accounts_list, error)
        """
        if not self.enabled:
            return [], 'Plaid is not enabled'

        plaid_item = PlaidItem.query.get(plaid_item_id)
        if not plaid_item:
            return [], 'Plaid item not found'

        try:
            # Get accounts with balances
            request = AccountsBalanceGetRequest(
                access_token=plaid_item.access_token
            )
            response = self.client.accounts_balance_get(request)

            accounts = []

            for account_data in response['accounts']:
                # Check if account already exists
                existing_account = PlaidAccount.query.filter_by(
                    account_id=account_data['account_id']
                ).first()

                if existing_account:
                    # Update existing account
                    existing_account.current_balance = account_data['balances']['current']
                    existing_account.available_balance = account_data['balances'].get('available')
                    existing_account.limit = account_data['balances'].get('limit')
                    account = existing_account
                else:
                    # Create new account
                    account = PlaidAccount(
                        item_id=plaid_item.id,
                        account_id=account_data['account_id'],
                        name=account_data['name'],
                        official_name=account_data.get('official_name'),
                        type=account_data['type'],
                        subtype=account_data.get('subtype'),
                        current_balance=account_data['balances']['current'],
                        available_balance=account_data['balances'].get('available'),
                        limit=account_data['balances'].get('limit'),
                        currency=account_data['balances'].get('iso_currency_code', 'USD'),
                        mask=account_data.get('mask')
                    )
                    db.session.add(account)

                accounts.append(account)

            plaid_item.last_successful_update = datetime.now()
            plaid_item.status = 'active'
            plaid_item.error = None

            db.session.commit()

            return accounts, None

        except Exception as e:
            logger.error(f"Failed to sync accounts: {str(e)}")
            plaid_item.status = 'error'
            plaid_item.error = str(e)
            db.session.commit()
            return [], str(e)

    def sync_transactions(self, plaid_item_id, start_date=None, end_date=None):
        """
        Sync transactions using Plaid Transactions Sync API

        Args:
            plaid_item_id: PlaidItem ID
            start_date: Start date (optional)
            end_date: End date (optional)

        Returns:
            tuple: (added_count, modified_count, removed_count, error)
        """
        if not self.enabled:
            return 0, 0, 0, 'Plaid is not enabled'

        plaid_item = PlaidItem.query.get(plaid_item_id)
        if not plaid_item:
            return 0, 0, 0, 'Plaid item not found'

        try:
            added = 0
            modified = 0
            removed = 0

            # Use sync API for incremental updates
            cursor = None  # Start from beginning
            has_more = True

            while has_more:
                request = TransactionsSyncRequest(
                    access_token=plaid_item.access_token,
                    cursor=cursor
                )
                response = self.client.transactions_sync(request)

                # Process added transactions
                for trans_data in response.get('added', []):
                    self._process_transaction(plaid_item.id, trans_data, 'add')
                    added += 1

                # Process modified transactions
                for trans_data in response.get('modified', []):
                    self._process_transaction(plaid_item.id, trans_data, 'modify')
                    modified += 1

                # Process removed transactions
                for trans_data in response.get('removed', []):
                    self._process_transaction(plaid_item.id, trans_data, 'remove')
                    removed += 1

                has_more = response.get('has_more', False)
                cursor = response.get('next_cursor')

            plaid_item.last_successful_update = datetime.now()
            db.session.commit()

            logger.info(f"Synced transactions: +{added}, ~{modified}, -{removed}")
            return added, modified, removed, None

        except Exception as e:
            logger.error(f"Failed to sync transactions: {str(e)}")
            return 0, 0, 0, str(e)

    def _process_transaction(self, plaid_item_id, trans_data, action='add'):
        """Process a single transaction"""
        if action == 'remove':
            # Remove transaction
            PlaidTransaction.query.filter_by(
                transaction_id=trans_data['transaction_id']
            ).delete()
            return

        # Find account
        plaid_account = PlaidAccount.query.filter_by(
            account_id=trans_data['account_id']
        ).first()

        if not plaid_account:
            return

        # Check if exists
        existing = PlaidTransaction.query.filter_by(
            transaction_id=trans_data['transaction_id']
        ).first()

        if existing:
            # Update
            existing.name = trans_data.get('name')
            existing.merchant_name = trans_data.get('merchant_name')
            existing.amount = trans_data['amount']
            existing.date = datetime.strptime(trans_data['date'], '%Y-%m-%d').date()
            existing.pending = trans_data.get('pending', False)
            existing.category = str(trans_data.get('category', []))
        else:
            # Create new
            transaction = PlaidTransaction(
                account_id=plaid_account.id,
                transaction_id=trans_data['transaction_id'],
                name=trans_data.get('name'),
                merchant_name=trans_data.get('merchant_name'),
                amount=trans_data['amount'],
                iso_currency_code=trans_data.get('iso_currency_code', 'USD'),
                date=datetime.strptime(trans_data['date'], '%Y-%m-%d').date(),
                authorized_date=datetime.strptime(trans_data['authorized_date'], '%Y-%m-%d').date() if trans_data.get('authorized_date') else None,
                category=str(trans_data.get('category', [])),
                personal_finance_category=trans_data.get('personal_finance_category', {}).get('primary'),
                pending=trans_data.get('pending', False)
            )
            db.session.add(transaction)

    def link_credit_account(self, plaid_account_id, credit_account_id):
        """
        Link a Plaid account to a credit account for auto-sync

        Args:
            plaid_account_id: PlaidAccount ID
            credit_account_id: CreditAccount ID

        Returns:
            tuple: (success, error)
        """
        plaid_account = PlaidAccount.query.get(plaid_account_id)
        credit_account = CreditAccount.query.get(credit_account_id)

        if not plaid_account or not credit_account:
            return False, 'Account not found'

        plaid_account.linked_credit_account_id = credit_account_id
        credit_account.plaid_account_id = plaid_account.account_id

        db.session.commit()

        return True, None

    def get_auth_data(self, plaid_item_id):
        """
        Get account and routing numbers

        Args:
            plaid_item_id: PlaidItem ID

        Returns:
            tuple: (auth_data, error)
        """
        if not self.enabled:
            return None, 'Plaid is not enabled'

        plaid_item = PlaidItem.query.get(plaid_item_id)
        if not plaid_item:
            return None, 'Plaid item not found'

        try:
            request = AuthGetRequest(
                access_token=plaid_item.access_token
            )
            response = self.client.auth_get(request)

            return {
                'accounts': response['accounts'],
                'numbers': response['numbers']
            }, None

        except Exception as e:
            logger.error(f"Failed to get auth data: {str(e)}")
            return None, str(e)

    def remove_item(self, plaid_item_id):
        """
        Remove a Plaid item (unlink bank)

        Args:
            plaid_item_id: PlaidItem ID

        Returns:
            tuple: (success, error)
        """
        plaid_item = PlaidItem.query.get(plaid_item_id)
        if not plaid_item:
            return False, 'Plaid item not found'

        try:
            # Delete from database (cascade will delete accounts and transactions)
            db.session.delete(plaid_item)
            db.session.commit()

            return True, None

        except Exception as e:
            logger.error(f"Failed to remove item: {str(e)}")
            db.session.rollback()
            return False, str(e)
