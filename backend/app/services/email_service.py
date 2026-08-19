import abc
import uuid
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger("email_service")


def render_banking_email_html(
    *,
    subject: str,
    headline: Optional[str] = None,
    opening: Optional[str] = None,
    body: Optional[str] = None,
    key_benefits: Optional[List[str]] = None,
    value_statement: Optional[str] = None,
    cta: Optional[str] = "Apply Now",
    image_url: Optional[str] = None,
    landing_page_url: Optional[str] = None,
    product_name: Optional[str] = "Banking Solution",
) -> str:
    """
    Renders an email-client safe, responsive HTML template with clickable product image,
    GenAI headline, opening, key benefit bullets, value statement, and CTA button.
    """
    safe_headline = headline or subject or f"Exclusive Offer: {product_name}"
    safe_destination = landing_page_url or "https://finzo.bank/products"
    safe_cta = cta or "Apply Now"

    # Build image section (only if image_url is provided and is a valid HTTPS/HTTP URL)
    image_html = ""
    if image_url:
        image_html = f"""
        <tr>
          <td align="center" style="padding: 0 0 24px 0;">
            <a href="{safe_destination}" target="_blank" style="text-decoration: none; display: block; border: 0;">
              <img src="{image_url}" alt="{product_name}" width="600" border="0" style="display: block; width: 100%; max-width: 600px; height: auto; border: 0; outline: none; margin: 0 auto; border-radius: 8px;" />
            </a>
          </td>
        </tr>
        """

    # Build opening section
    opening_html = ""
    if opening:
        opening_html = f"""
        <tr>
          <td style="color: #334155; font-size: 16px; line-height: 1.6; padding: 0 0 20px 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
            {opening}
          </td>
        </tr>
        """
    elif body and not key_benefits:
        # Fallback for plain body text
        formatted_body = "<br><br>".join(body.split("\n\n"))
        opening_html = f"""
        <tr>
          <td style="color: #334155; font-size: 15px; line-height: 1.6; padding: 0 0 20px 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
            {formatted_body}
          </td>
        </tr>
        """

    # Build key benefits bullets
    benefits_html = ""
    if key_benefits and len(key_benefits) > 0:
        bullet_rows = ""
        for b in key_benefits:
            bullet_rows += f"""
            <tr style="vertical-align: top;">
              <td style="width: 24px; padding: 6px 0; font-size: 16px; color: #0284c7;">✦</td>
              <td style="padding: 6px 0 6px 8px; color: #1e293b; font-size: 15px; line-height: 1.5; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                {b}
              </td>
            </tr>
            """
        benefits_html = f"""
        <tr>
          <td style="padding: 12px 0 20px 0;">
            <div style="background-color: #f8fafc; border-radius: 8px; padding: 16px 20px; border: 1px solid #e2e8f0;">
              <div style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.75px; margin-bottom: 8px;">
                Key Highlights
              </div>
              <table border="0" cellpadding="0" cellspacing="0" width="100%">
                {bullet_rows}
              </table>
            </div>
          </td>
        </tr>
        """

    # Build value statement ("Why It Matters")
    value_html = ""
    if value_statement:
        value_html = f"""
        <tr>
          <td style="padding: 0 0 24px 0; border-left: 3px solid #0284c7; padding-left: 16px; margin-bottom: 20px;">
            <div style="font-size: 11px; font-weight: 700; color: #0284c7; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
              Why this fits your goals
            </div>
            <div style="color: #475569; font-size: 14px; line-height: 1.5; font-style: italic; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
              {value_statement}
            </div>
          </td>
        </tr>
        """

    # Build CTA button
    cta_html = f"""
    <tr>
      <td align="center" style="padding: 16px 0 28px 0;">
        <table border="0" cellpadding="0" cellspacing="0">
          <tr>
            <td align="center" style="border-radius: 6px; background-color: #0284c7;">
              <a href="{safe_destination}" target="_blank" style="font-size: 15px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #ffffff; text-decoration: none; padding: 14px 32px; display: inline-block; font-weight: 600; letter-spacing: 0.25px; border-radius: 6px;">
                {safe_cta} &rarr;
              </a>
            </td>
          </tr>
        </table>
      </td>
    </tr>
    """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f1f5f9; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
  <table border="0" cellpadding="0" cellspacing="0" width="100%" style="background-color: #f1f5f9; padding: 32px 16px;">
    <tr>
      <td align="center">
        <!-- Main Email Container -->
        <table border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 16px rgba(0,0,0,0.05); border: 1px solid #e2e8f0;">
          
          <!-- Header Banner -->
          <tr>
            <td style="background-color: #0f172a; padding: 24px 32px; text-align: left;">
              <table border="0" cellpadding="0" cellspacing="0" width="100%">
                <tr>
                  <td>
                    <span style="color: #38bdf8; font-size: 20px; font-weight: 800; letter-spacing: -0.5px;">FINZO</span>
                    <span style="color: #94a3b8; font-size: 12px; margin-left: 8px; font-weight: 500;">Banking Solutions</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Email Content Body -->
          <tr>
            <td style="padding: 32px;">
              <table border="0" cellpadding="0" cellspacing="0" width="100%">
                
                {image_html}

                <!-- Headline -->
                <tr>
                  <td style="color: #0f172a; font-size: 22px; font-weight: 700; line-height: 1.35; padding: 0 0 16px 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                    {safe_headline}
                  </td>
                </tr>

                {opening_html}
                {benefits_html}
                {value_html}
                {cta_html}

              </table>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background-color: #f8fafc; padding: 24px 32px; border-top: 1px solid #e2e8f0; text-align: center; color: #94a3b8; font-size: 12px; line-height: 1.6;">
              <p style="margin: 0 0 8px 0;">This personalized communication is brought to you by Finzo Financial Services.</p>
              <p style="margin: 0; font-size: 11px; color: #cbd5e1;">Subject to applicable terms, credit criteria and underwriting policies. &copy; 2026 Finzo Bank Inc.</p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
import os
import base64


def build_sendgrid_payload(
    to_email: str,
    subject: str,
    body: str,
    from_email: str,
    from_name: str,
    cta: str = "Apply Now",
    *,
    headline: Optional[str] = None,
    opening: Optional[str] = None,
    key_benefits: Optional[List[str]] = None,
    value_statement: Optional[str] = None,
    image_url: Optional[str] = None,
    landing_page_url: Optional[str] = None,
    product_name: Optional[str] = None,
    product_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Constructs the SendGrid v3 API payload with inline CID-embedded product image attachments.
    When a valid local product image exists for P001-P010, encodes it as an inline MIME attachment
    (disposition='inline', content_id='finzo-product-Pxxx') and updates the HTML <img src='cid:finzo-product-Pxxx'>.
    """
    from app.services.product_asset_service import product_asset_service

    # 1. Resolve product ID and local image path
    pid = product_asset_service.resolve_product_id(product_id or product_name or "")
    local_image_path = product_asset_service.get_product_image_path(pid) if pid else None
    cid = product_asset_service.get_product_cid(pid) if pid else None

    attachments: List[Dict[str, str]] = []
    effective_img_src = image_url

    if local_image_path and os.path.exists(local_image_path) and cid:
        try:
            with open(local_image_path, "rb") as img_file:
                img_bytes = img_file.read()
            b64_content = base64.b64encode(img_bytes).decode("ascii")
            filename = f"{pid}.png"
            attachments.append({
                "content": b64_content,
                "type": "image/png",
                "filename": filename,
                "disposition": "inline",
                "content_id": cid,
            })
            effective_img_src = f"cid:{cid}"
        except Exception as e:
            logger.warning(f"Failed to read local product image '{local_image_path}' for inline CID: {e}")
    elif image_url and image_url.startswith("cid:"):
        effective_img_src = image_url

    # 2. Render responsive HTML with inline CID or fallback URL
    html_content = render_banking_email_html(
        subject=subject,
        headline=headline,
        opening=opening,
        body=body,
        key_benefits=key_benefits,
        value_statement=value_statement,
        cta=cta,
        image_url=effective_img_src,
        landing_page_url=landing_page_url,
        product_name=product_name,
    )

    plain_text_value = f"{body}\n\n{cta}: {landing_page_url or ''}" if cta else body

    payload: Dict[str, Any] = {
        "personalizations": [
            {
                "to": [{"email": to_email}],
                "subject": subject
            }
        ],
        "from": {
            "email": from_email,
            "name": from_name
        },
        "content": [
            {
                "type": "text/plain",
                "value": plain_text_value
            },
            {
                "type": "text/html",
                "value": html_content
            }
        ]
    }

    if attachments:
        payload["attachments"] = attachments

    return {
        "payload": payload,
        "html_rendered": html_content,
        "effective_image_src": effective_img_src,
        "cid": cid,
        "attachments": attachments,
    }


class BaseEmailProvider(abc.ABC):
    """Abstract Base Class for email dispatch providers."""
    @abc.abstractmethod
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        cta: str = "Apply Now",
        *,
        headline: Optional[str] = None,
        opening: Optional[str] = None,
        key_benefits: Optional[List[str]] = None,
        value_statement: Optional[str] = None,
        image_url: Optional[str] = None,
        landing_page_url: Optional[str] = None,
        product_name: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Send an email message through the provider.
        Returns a dictionary containing delivery metadata.
        """
        pass


class MockEmailProvider(BaseEmailProvider):
    """
    Mock Email Provider that simulates successful email dispatch without making 
    external network calls. Generates a unique message ID for each attempt.
    """
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        cta: str = "Apply Now",
        *,
        headline: Optional[str] = None,
        opening: Optional[str] = None,
        key_benefits: Optional[List[str]] = None,
        value_statement: Optional[str] = None,
        image_url: Optional[str] = None,
        landing_page_url: Optional[str] = None,
        product_name: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        unique_id = f"MOCK-EMAIL-{uuid.uuid4().hex.upper()}"
        
        bundle = build_sendgrid_payload(
            to_email=to_email,
            subject=subject,
            body=body,
            from_email="noreply@finzo.com",
            from_name="Finzo Support",
            cta=cta,
            headline=headline,
            opening=opening,
            key_benefits=key_benefits,
            value_statement=value_statement,
            image_url=image_url,
            landing_page_url=landing_page_url,
            product_name=product_name,
            product_id=product_id,
        )

        rendered_html = bundle["html_rendered"]
        effective_img = bundle["effective_image_src"]

        logger.info(
            f"[MOCK EMAIL DISPATCH] Sent to: {to_email} | Message ID: {unique_id} | Image: {effective_img} | Subject: '{subject}'"
        )
        print(
            f"\n[MOCK EMAIL DISPATCH] Sent to: {to_email} | Message ID: {unique_id} | Product Image: {effective_img} | Landing: {landing_page_url} | Subject: '{subject}'\n"
        )

        return {
            "message_id": unique_id,
            "channel": "email",
            "status": "sent",
            "provider": "mock_email",
            "html_rendered": rendered_html,
            "payload": bundle["payload"],
            "attachments": bundle["attachments"],
        }


class SendGridEmailProvider(BaseEmailProvider):
    """
    SendGrid Email Provider that sends an email using the SendGrid v3 API with rich HTML,
    inline CID product images, and plain text fallback.
    """
    def __init__(self):
        from app.config import settings
        self.api_key = settings.SENDGRID_API_KEY
        self.from_email = settings.EMAIL_FROM or "noreply@finzo.com"
        self.from_name = settings.EMAIL_FROM_NAME or "Finzo Support"
        self.api_url = "https://api.sendgrid.com/v3/mail/send"

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        cta: str = "Apply Now",
        *,
        headline: Optional[str] = None,
        opening: Optional[str] = None,
        key_benefits: Optional[List[str]] = None,
        value_statement: Optional[str] = None,
        image_url: Optional[str] = None,
        landing_page_url: Optional[str] = None,
        product_name: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not self.api_key:
            logger.error("[SENDGRID EMAIL] Missing SENDGRID_API_KEY")
            from fastapi import HTTPException
            raise HTTPException(
                status_code=500,
                detail="Configuration Error: Missing SendGrid API Key for live dispatch."
            )
        
        import httpx
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        bundle = build_sendgrid_payload(
            to_email=to_email,
            subject=subject,
            body=body,
            from_email=self.from_email,
            from_name=self.from_name,
            cta=cta,
            headline=headline,
            opening=opening,
            key_benefits=key_benefits,
            value_statement=value_statement,
            image_url=image_url,
            landing_page_url=landing_page_url,
            product_name=product_name,
            product_id=product_id,
        )

        payload = bundle["payload"]
        html_content = bundle["html_rendered"]
        effective_img = bundle["effective_image_src"]
        attachments = bundle["attachments"]

        # Safe Email Image Debug Log (No API keys or base64 data logged)
        has_cid_in_html = "cid:" in html_content
        has_localhost = "localhost" in html_content or "127.0.0.1" in html_content
        has_assets_domain = "assets.finzobank.com" in html_content

        logger.info(
            f"\n=== EMAIL IMAGE DEBUG ===\n"
            f"Product: {product_name} (ID: {product_id})\n"
            f"Image Source in HTML: {effective_img}\n"
            f"Inline Attachments Count: {len(attachments)}\n"
            f"HTML contains <img>: {'<img' in html_content}\n"
            f"HTML contains cid: {has_cid_in_html}\n"
            f"HTML contains localhost: {has_localhost}\n"
            f"HTML contains assets.finzobank.com: {has_assets_domain}\n"
            f"========================="
        )

        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(self.api_url, headers=headers, json=payload)
                
            if response.status_code >= 400:
                logger.error(f"[SENDGRID EMAIL] Failed to send to {to_email}. Status: {response.status_code}. Response: {response.text}")
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=502,
                    detail=f"SendGrid API Error {response.status_code}: {response.text}"
                )
                
            message_id = response.headers.get("x-message-id", f"SENDGRID-{uuid.uuid4().hex.upper()}")
            
            logger.info(f"[SENDGRID EMAIL] Successfully sent email to {to_email} | Message ID: {message_id}")
            return {
                "message_id": message_id,
                "channel": "email",
                "status": "sent",
                "provider": "sendgrid"
            }
            
        except Exception as e:
            logger.error(f"[SENDGRID EMAIL] Exception during send_email to {to_email}: {e}")
            return {
                "message_id": "N/A",
                "channel": "email",
                "status": "failed",
                "provider": "sendgrid",
                "error": str(e)
            }
