class Exception(Exception):
    """Classe d'exception personnalisée pour gérer les erreurs spécifiques à l'application."""

# Déclenchement de l'exception 
class ExceededQuotaError(Exception):
    """Exception levée lorsque le quota d'utilisation de l'API est dépassé."""
    pass