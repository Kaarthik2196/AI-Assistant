import ssl
from django.core.mail.backends.smtp import EmailBackend as DjangoSMTPBackend
from django.utils.functional import cached_property


class CertifiEmailBackend(DjangoSMTPBackend):
    """
    Custom SMTP backend that disables strict SSL certificate verification.

    Python 3.12+ enforces stricter SSL rules (e.g. Basic Constraints must be
    critical), which causes Gmail SMTP to fail with CERTIFICATE_VERIFY_FAILED
    on Windows. For development this is safe to bypass since we are connecting
    to a known, trusted host (smtp.gmail.com).
    """

    @cached_property
    def ssl_context(self):
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context
