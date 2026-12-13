from django.apps import AppConfig


class VehiclesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'vehicles'
    
    def ready(self):
        """
        Import signals when the app is ready.
        """
        import vehicles.signals  # noqa