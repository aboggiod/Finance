"""
Notification Service
In-app and email notifications
"""
from datetime import datetime, timedelta, date
import pytz

from ..models import db, Notification, User, Bill, CreditAccount, UserSettings
from .email_service import EmailService


class NotificationService:
    """Notification service"""

    @staticmethod
    def create_notification(user_id, title, message, type='info', action_url=None,
                          action_text=None, related_entity_type=None, related_entity_id=None):
        """
        Create an in-app notification

        Args:
            user_id: User ID
            title: Notification title
            message: Notification message
            type: Notification type (info, warning, error, success)
            action_url: Optional action URL
            action_text: Optional action button text
            related_entity_type: Optional related entity type
            related_entity_id: Optional related entity ID

        Returns:
            Notification: Created notification
        """
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=type,
            action_url=action_url,
            action_text=action_text,
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id
        )

        db.session.add(notification)
        db.session.commit()

        return notification

    @staticmethod
    def send_bill_reminders():
        """
        Send reminders for upcoming bills (run daily via cron)

        Returns:
            int: Number of reminders sent
        """
        count = 0
        today = date.today()

        # Get all users with email notifications enabled
        users = db.session.query(User).join(UserSettings).filter(
            UserSettings.email_notifications == True,
            UserSettings.notify_bill_reminders == True,
            User.is_active == True
        ).all()

        for user in users:
            # Get bills due in 3 days
            bills_3_days = Bill.query.filter(
                Bill.user_id == user.id,
                Bill.status == 'pending',
                Bill.due_date == today + timedelta(days=3)
            ).all()

            for bill in bills_3_days:
                # Send email
                EmailService.send_bill_reminder(user, bill, 3)

                # Create in-app notification
                NotificationService.create_notification(
                    user.id,
                    f"Bill due in 3 days: {bill.name}",
                    f"${float(bill.amount):.2f} due on {bill.due_date.strftime('%m/%d/%Y')}",
                    type='warning',
                    action_url='/bills',
                    action_text='View Bills',
                    related_entity_type='bill',
                    related_entity_id=bill.id
                )
                count += 1

            # Get bills due tomorrow
            bills_1_day = Bill.query.filter(
                Bill.user_id == user.id,
                Bill.status == 'pending',
                Bill.due_date == today + timedelta(days=1)
            ).all()

            for bill in bills_1_day:
                EmailService.send_bill_reminder(user, bill, 1)
                NotificationService.create_notification(
                    user.id,
                    f"⚠️ Bill due tomorrow: {bill.name}",
                    f"${float(bill.amount):.2f} due tomorrow",
                    type='error',
                    action_url='/bills',
                    action_text='Pay Now',
                    related_entity_type='bill',
                    related_entity_id=bill.id
                )
                count += 1

        return count

    @staticmethod
    def send_low_balance_alerts():
        """
        Send low balance alerts (run daily via cron)

        Returns:
            int: Number of alerts sent
        """
        count = 0

        # Get all users with notifications enabled
        users = db.session.query(User).join(UserSettings).filter(
            UserSettings.email_notifications == True,
            UserSettings.notify_low_balance == True,
            User.is_active == True
        ).all()

        for user in users:
            settings = user.settings

            # Check if available balance is low
            available = float(settings.account_balance) - float(settings.cushion_amount)

            if available < 100:  # Less than $100 available
                # Send email
                EmailService.send_low_balance_warning(
                    user,
                    settings.account_balance,
                    settings.cushion_amount
                )

                # Create notification
                NotificationService.create_notification(
                    user.id,
                    "⚠️ Low Balance Alert",
                    f"Available balance: ${available:.2f}",
                    type='error',
                    action_url='/dashboard',
                    action_text='View Dashboard'
                )
                count += 1

        return count

    @staticmethod
    def send_weekly_summaries():
        """
        Send weekly financial summaries (run weekly via cron)

        Returns:
            int: Number of summaries sent
        """
        from .analytics_service import AnalyticsService

        count = 0

        # Get all users with weekly summary enabled
        users = db.session.query(User).join(UserSettings).filter(
            UserSettings.email_notifications == True,
            UserSettings.notify_weekly_summary == True,
            User.is_active == True
        ).all()

        for user in users:
            # Get last 7 days summary
            summary = AnalyticsService.get_monthly_summary(user.id)

            # Send email
            EmailService.send_weekly_summary(user, summary)
            count += 1

        return count

    @staticmethod
    def mark_as_read(notification_id):
        """
        Mark notification as read

        Args:
            notification_id: Notification ID

        Returns:
            bool: Success status
        """
        notification = Notification.query.get(notification_id)
        if not notification:
            return False

        notification.read = True
        notification.read_at = datetime.now(pytz.UTC)
        db.session.commit()

        return True

    @staticmethod
    def mark_all_as_read(user_id):
        """
        Mark all notifications as read for a user

        Args:
            user_id: User ID

        Returns:
            int: Number of notifications marked as read
        """
        count = Notification.query.filter_by(
            user_id=user_id,
            read=False
        ).update({'read': True, 'read_at': datetime.now(pytz.UTC)})

        db.session.commit()

        return count

    @staticmethod
    def get_unread_count(user_id):
        """
        Get count of unread notifications

        Args:
            user_id: User ID

        Returns:
            int: Unread count
        """
        return Notification.query.filter_by(
            user_id=user_id,
            read=False
        ).count()
