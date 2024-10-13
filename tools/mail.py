from mailersend import emails
import base64


class Email(object):
    def __init__(self, api_token: str, domain: str):
        self.API_TOKEN = api_token
        self.DOMAIN = domain

    def send_mail(
        self,
        sender_email_name,
        sender_name,
        receiver_email,
        subject,
        body_text,
        attach_data:bytes,
        file_name,
    ):
        mailer = emails.NewEmail(self.API_TOKEN)
        mail_body = {}
        mail_from = {
            "name": sender_name,
            "email": f"{sender_email_name}@{self.DOMAIN}",
        }
        recipients = [
            {
                "email": receiver_email,
            }
        ]
        att_base64 = base64.b64encode(bytes(attach_data))
        attachments = [
            {
                "id": "my-attached-file",
                "filename": file_name,
                "content": f"{att_base64.decode('ascii')}",
                "disposition": "attachment",
            }
        ]
        mailer.set_mail_from(mail_from, mail_body)
        mailer.set_mail_to(recipients, mail_body)
        mailer.set_subject(subject, mail_body)
        mailer.set_plaintext_content(body_text, mail_body)
        mailer.set_attachments(attachments, mail_body)

        return mailer.send(mail_body)
