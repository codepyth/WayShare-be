from django.contrib import admin
from django.test import RequestFactory, TestCase

from apps.core.admin import SoftDeleteAdmin


class SoftDeleteAdminTests(TestCase):
    def test_deleted_at_is_read_only_in_every_soft_delete_admin(self):
        # Regression: deleted_at was editable in the Add city form, so a city was saved
        # already soft-deleted and never appeared in the pickup-point city dropdown.
        request = RequestFactory().get("/admin/")
        soft_delete_admins = [a for a in admin.site._registry.values() if isinstance(a, SoftDeleteAdmin)]
        self.assertTrue(soft_delete_admins)
        for model_admin in soft_delete_admins:
            with self.subTest(model=model_admin.model.__name__):
                self.assertIn("deleted_at", model_admin.get_readonly_fields(request))
