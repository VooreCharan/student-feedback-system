import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import Config

class EmailService:
    def __init__(self):
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.username = Config.SMTP_USERNAME
        self.password = Config.SMTP_PASSWORD
        self.sender = Config.SENDER_EMAIL
    
    def send_performance_report(self, teacher_email, teacher_name, report_data):
        """Send performance report email to teacher"""
        
        # Check if email configuration is set
        if not self.username or not self.password:
            print("WARNING: Email credentials not configured in .env file")
            return {
                'success': False, 
                'error': 'Email service not configured. Please set SMTP credentials in .env file'
            }
        
        msg = MIMEMultipart('alternative')
        msg['From'] = self.sender or self.username
        msg['To'] = teacher_email
        msg['Subject'] = f'Teaching Performance Report - {datetime.now().strftime("%B %Y")}'
        
        # Create HTML email body
        html_body = self.create_report_html(teacher_name, report_data)
        
        # Attach HTML content
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        try:
            print(f"Connecting to SMTP server: {self.smtp_server}:{self.smtp_port}")
            
            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.set_debuglevel(1)  # Enable debug output
            server.starttls()
            
            print(f"Logging in with username: {self.username}")
            server.login(self.username, self.password)
            
            print(f"Sending email to: {teacher_email}")
            # Send email
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email sent successfully to {teacher_email}")
            return {'success': True, 'message': 'Email sent successfully'}
            
        except smtplib.SMTPAuthenticationError as e:
            error_msg = f'SMTP Authentication failed. Please check your email and password in .env file. Error: {str(e)}'
            print(f"❌ {error_msg}")
            return {'success': False, 'error': error_msg}
        
        except smtplib.SMTPException as e:
            error_msg = f'SMTP Error: {str(e)}'
            print(f"❌ {error_msg}")
            return {'success': False, 'error': error_msg}
        
        except Exception as e:
            error_msg = f'Email error: {str(e)}'
            print(f"❌ {error_msg}")
            return {'success': False, 'error': error_msg}
    
    def create_report_html(self, teacher_name, report_data):
        """Create HTML formatted email report"""
        
        performance_color = '#4CAF50' if report_data['performance_percentage'] >= 80 else '#FF9800' if report_data['performance_percentage'] >= 60 else '#f44336'
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    margin: 0;
                    padding: 0;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f9f9f9;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px 20px;
                    text-align: center;
                    border-radius: 10px 10px 0 0;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                }}
                .content {{
                    background: white;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .metric {{
                    background-color: #f4f4f4;
                    padding: 20px;
                    margin: 15px 0;
                    border-left: 5px solid {performance_color};
                    border-radius: 5px;
                }}
                .metric-label {{
                    font-weight: bold;
                    color: #666;
                    font-size: 14px;
                    text-transform: uppercase;
                }}
                .metric-value {{
                    font-size: 32px;
                    font-weight: bold;
                    color: {performance_color};
                    margin: 10px 0;
                }}
                .insights {{
                    margin: 25px 0;
                    padding: 20px;
                    background-color: #fff3cd;
                    border-left: 5px solid #ffc107;
                    border-radius: 5px;
                }}
                .insights h3 {{
                    margin-top: 0;
                    color: #856404;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #ddd;
                    text-align: center;
                    color: #777;
                    font-size: 13px;
                }}
                .emoji {{
                    font-size: 24px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Teaching Performance Report</h1>
                    <p style="margin: 10px 0 0 0; opacity: 0.9;">{datetime.now().strftime("%B %Y")}</p>
                </div>
                
                <div class="content">
                    <p style="font-size: 16px;"><strong>Dear {teacher_name},</strong></p>
                    
                    <p>Here is your teaching performance report based on anonymous student feedback collected this month.</p>
                    
                    <div class="metric">
                        <div class="metric-label">Overall Performance Score</div>
                        <div class="metric-value">{report_data['performance_percentage']:.1f}%</div>
                    </div>
                    
                    <div class="metric">
                        <div class="metric-label">Total Feedback Received</div>
                        <div class="metric-value">{report_data['total_feedbacks']}</div>
                    </div>
                    
                    <div class="metric">
                        <div class="metric-label">Average Sentiment Score</div>
                        <div class="metric-value">{report_data['average_sentiment']:.2f}</div>
                        <p style="margin: 5px 0 0 0; color: #666; font-size: 12px;">Scale: -1 (negative) to +1 (positive)</p>
                    </div>
                    
                    <div class="insights">
                        <h3>🤖 AI-Generated Insights & Recommendations</h3>
                        <div style="white-space: pre-line; line-height: 1.8;">{report_data['insights']}</div>
                    </div>
                    
                    <p style="margin-top: 25px;">This report is generated from completely anonymous student feedback. Student identities are protected and cannot be traced back to individual responses.</p>
                    
                    <p>We encourage you to use these insights for continuous improvement in teaching quality.</p>
                    
                    <div class="footer">
                        <p><strong>Academic Feedback System</strong></p>
                        <p>This is an automated report. Please do not reply to this email.</p>
                        <p style="margin-top: 10px; font-size: 11px;">Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
    
    def test_connection(self):
        """Test email server connection"""
        try:
            print("Testing email connection...")
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.set_debuglevel(1)
            server.starttls()
            server.login(self.username, self.password)
            server.quit()
            print("✅ Email connection successful!")
            return True
        except Exception as e:
            print(f"❌ Email connection failed: {e}")
            return False
