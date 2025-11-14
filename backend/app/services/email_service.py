"""
Email Service
Handles email notifications
"""
try:
    from flask_mail import Mail, Message
    MAIL_AVAILABLE = True
except ImportError:
    MAIL_AVAILABLE = False
    # Create mock classes
    class Mail:
        def init_app(self, app): pass
        def send(self, msg): pass
    class Message:
        def __init__(self, *args, **kwargs): pass

from flask import current_app, render_template_string
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

mail = Mail()


class EmailService:
    """Email service for notifications"""

    @staticmethod
    def send_email(to, subject, html_body, text_body=None):
        """
        Send email

        Args:
            to: Recipient email
            subject: Email subject
            html_body: HTML body
            text_body: Plain text body (optional)

        Returns:
            bool: Success status
        """
        if not current_app.config.get('MAIL_ENABLED'):
            logger.info(f"Email disabled. Would send: {subject} to {to}")
            return True

        try:
            msg = Message(
                subject=subject,
                recipients=[to] if isinstance(to, str) else to,
                html=html_body,
                body=text_body or "Please view this email in HTML format"
            )
            mail.send(msg)
            logger.info(f"Email sent: {subject} to {to}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False

    @staticmethod
    def send_welcome_email(user):
        """Send welcome email to new user"""
        subject = f"Welcome to {current_app.config['APP_NAME']}!"

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                <h1 style="color: white; margin: 0;">Welcome to Financial Dashboard!</h1>
            </div>
            <div style="padding: 30px; background: #f7f7f7;">
                <h2>Hello {user.first_name or user.username}!</h2>
                <p>Thank you for joining Financial Dashboard. We're excited to help you take control of your finances.</p>

                <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3>Getting Started:</h3>
                    <ul>
                        <li>✅ Set up your financial profile</li>
                        <li>💳 Add your bills and credit accounts</li>
                        <li>🎯 Create financial goals</li>
                        <li>🔐 Enable 2FA for extra security</li>
                        <li>🏦 Connect your bank accounts with Plaid</li>
                    </ul>
                </div>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{current_app.config['APP_URL']}/dashboard"
                       style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Go to Dashboard
                    </a>
                </div>

                <p style="color: #666; font-size: 14px;">
                    If you have any questions, feel free to reach out to our support team.
                </p>
            </div>
            <div style="background: #333; color: #999; padding: 20px; text-align: center; font-size: 12px;">
                <p>&copy; 2025 Financial Dashboard. All rights reserved.</p>
            </div>
        </body>
        </html>
        """

        return EmailService.send_email(user.email, subject, html)

    @staticmethod
    def send_bill_reminder(user, bill, days_until_due):
        """Send bill payment reminder"""
        subject = f"💰 Reminder: {bill.name} due in {days_until_due} days"

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: #ff9800; padding: 20px; text-align: center;">
                <h1 style="color: white; margin: 0;">📅 Bill Payment Reminder</h1>
            </div>
            <div style="padding: 30px; background: #f7f7f7;">
                <h2>Hello {user.first_name or user.username},</h2>
                <p>This is a reminder that you have an upcoming bill payment:</p>

                <div style="background: white; padding: 20px; border-radius: 8px; border-left: 4px solid #ff9800;">
                    <h3 style="margin-top: 0;">{bill.emoji} {bill.name}</h3>
                    <p style="font-size: 24px; font-weight: bold; color: #333; margin: 10px 0;">
                        ${float(bill.amount):.2f}
                    </p>
                    <p style="color: #666;">Due in <strong>{days_until_due} days</strong></p>
                    <p style="color: #999; font-size: 14px;">Category: {bill.category}</p>
                </div>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{current_app.config['APP_URL']}/bills"
                       style="background: #ff9800; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Bills
                    </a>
                </div>
            </div>
        </body>
        </html>
        """

        return EmailService.send_email(user.email, subject, html)

    @staticmethod
    def send_low_balance_warning(user, current_balance, cushion_amount):
        """Send low balance warning"""
        subject = "⚠️ Low Balance Alert"

        available = float(current_balance) - float(cushion_amount)

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: #f44336; padding: 20px; text-align: center;">
                <h1 style="color: white; margin: 0;">⚠️ Low Balance Alert</h1>
            </div>
            <div style="padding: 30px; background: #f7f7f7;">
                <h2>Hello {user.first_name or user.username},</h2>
                <p>Your account balance is running low.</p>

                <div style="background: white; padding: 20px; border-radius: 8px; border-left: 4px solid #f44336;">
                    <p style="color: #666; margin: 5px 0;">Current Balance:</p>
                    <p style="font-size: 28px; font-weight: bold; color: #333; margin: 10px 0;">
                        ${float(current_balance):.2f}
                    </p>
                    <p style="color: #666; margin: 5px 0;">Available (after cushion):</p>
                    <p style="font-size: 24px; font-weight: bold; color: #f44336; margin: 10px 0;">
                        ${available:.2f}
                    </p>
                </div>

                <p style="margin-top: 20px;">Consider reviewing your upcoming expenses and income to avoid overdrafts.</p>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{current_app.config['APP_URL']}/dashboard"
                       style="background: #f44336; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Dashboard
                    </a>
                </div>
            </div>
        </body>
        </html>
        """

        return EmailService.send_email(user.email, subject, html)

    @staticmethod
    def send_weekly_summary(user, summary_data):
        """Send weekly financial summary"""
        subject = "📊 Your Weekly Financial Summary"

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                <h1 style="color: white; margin: 0;">📊 Weekly Summary</h1>
            </div>
            <div style="padding: 30px; background: #f7f7f7;">
                <h2>Hello {user.first_name or user.username},</h2>
                <p>Here's your financial summary for the past week:</p>

                <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3>💰 Financial Overview</h3>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px;">
                        <div style="background: #e8f5e9; padding: 15px; border-radius: 5px;">
                            <p style="margin: 0; color: #666; font-size: 14px;">Income</p>
                            <p style="margin: 5px 0 0 0; font-size: 20px; font-weight: bold; color: #4caf50;">
                                +${summary_data.get('income', 0):.2f}
                            </p>
                        </div>
                        <div style="background: #ffebee; padding: 15px; border-radius: 5px;">
                            <p style="margin: 0; color: #666; font-size: 14px;">Expenses</p>
                            <p style="margin: 5px 0 0 0; font-size: 20px; font-weight: bold; color: #f44336;">
                                -${summary_data.get('expenses', 0):.2f}
                            </p>
                        </div>
                    </div>
                </div>

                <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3>📋 Quick Stats</h3>
                    <ul>
                        <li>Bills paid: {summary_data.get('bills_paid', 0)}</li>
                        <li>Upcoming bills: {summary_data.get('upcoming_bills', 0)}</li>
                        <li>Credit utilization: {summary_data.get('credit_utilization', 0):.1f}%</li>
                    </ul>
                </div>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{current_app.config['APP_URL']}/analytics"
                       style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Full Report
                    </a>
                </div>
            </div>
        </body>
        </html>
        """

        return EmailService.send_email(user.email, subject, html)

    @staticmethod
    def send_password_reset(user, reset_token):
        """Send password reset email"""
        subject = "🔐 Password Reset Request"

        reset_url = f"{current_app.config['APP_URL']}/reset-password?token={reset_token}"

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: #333; padding: 20px; text-align: center;">
                <h1 style="color: white; margin: 0;">🔐 Password Reset</h1>
            </div>
            <div style="padding: 30px; background: #f7f7f7;">
                <h2>Hello {user.first_name or user.username},</h2>
                <p>We received a request to reset your password. Click the button below to create a new password:</p>

                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_url}"
                       style="background: #667eea; color: white; padding: 15px 40px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                        Reset Password
                    </a>
                </div>

                <p style="color: #666; font-size: 14px;">
                    This link will expire in 1 hour. If you didn't request this reset, please ignore this email.
                </p>

                <div style="background: #fff3cd; padding: 15px; border-radius: 5px; margin-top: 20px;">
                    <p style="margin: 0; font-size: 14px;">
                        <strong>Security Tip:</strong> Never share your password with anyone.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        return EmailService.send_email(user.email, subject, html)
