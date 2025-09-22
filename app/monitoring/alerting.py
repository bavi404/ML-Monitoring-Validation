from __future__ import annotations

import json
import smtplib
from email.message import EmailMessage
from typing import Optional

import requests

from app.config import AlertsConfig
from app.utils.logging import get_logger


logger = get_logger(__name__)


class Alerter:
    def __init__(self, cfg: AlertsConfig):
        self.cfg = cfg

    def send(self, subject: str, message: str) -> None:
        sent = False
        if self.cfg.slack_webhook:
            try:
                self._send_slack(subject, message)
                sent = True
            except Exception as exc:  # noqa: BLE001
                logger.error("Slack alert failed: %s", exc)
        if self.cfg.email.to_addr and self.cfg.email.smtp_host:
            try:
                self._send_email(subject, message)
                sent = True
            except Exception as exc:  # noqa: BLE001
                logger.error("Email alert failed: %s", exc)
        if not sent:
            logger.warning("No alert channels configured; dropping alert: %s", subject)

    def _send_slack(self, subject: str, message: str) -> None:
        payload = {"text": f"*{subject}*\n{message}"}
        resp = requests.post(self.cfg.slack_webhook, data=json.dumps(payload), timeout=10)
        resp.raise_for_status()

    def _send_email(self, subject: str, message: str) -> None:
        email_cfg = self.cfg.email
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = email_cfg.from_addr
        msg["To"] = email_cfg.to_addr
        msg.set_content(message)
        with smtplib.SMTP(email_cfg.smtp_host, email_cfg.smtp_port, timeout=10) as server:
            server.starttls()
            if email_cfg.smtp_user and email_cfg.smtp_password:
                server.login(email_cfg.smtp_user, email_cfg.smtp_password)
            server.send_message(msg)


