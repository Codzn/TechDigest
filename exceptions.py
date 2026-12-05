class TechDigestError(Exception):
    """Classe d'exception personnalisée pour gérer les erreurs spécifiques à l'application."""

# Déclenchement de l'exception 
class ExceededQuotaError(TechDigestError):
    """Exception levée lorsque le quota d'utilisation de l'API est dépassé."""
    pass

class SummarizationError(TechDigestError):
    """Exception levée pour les erreurs de résumé d'article."""
    pass