"""MVP local-account demonstration policy, not clinician identity or chart authority."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db import connection

from hipercare.organizations.models import Membership, Organization


def authorize_synthetic(*, user, organization_id):
    if not settings.HIPERCARE_ALLOW_SYNTHETIC_PIPELINES or settings.APP_ENV not in {
        "development",
        "test",
        "ci",
    }:
        raise PermissionDenied("Synthetic pipeline access denied")
    # Lock existing identity facts when the caller is committing state. Revoking
    # these rows serializes with the decision; there is no permission cache.
    orgs = Organization.objects.filter(pk=organization_id, is_active=True)
    users = get_user_model().objects.filter(pk=user.pk, is_active=True)
    memberships = Membership.objects.filter(
        organization_id=organization_id,
        user_id=user.pk,
        is_active=True,
        role=Membership.Role.PHYSICIAN,
    )
    if connection.in_atomic_block:
        orgs, users, memberships = (q.select_for_update() for q in (orgs, users, memberships))
    if not list(orgs) or not list(users) or not list(memberships):
        raise PermissionDenied("Synthetic pipeline access denied")


def authorize_run(*, user, run):
    authorize_synthetic(user=user, organization_id=run.job.organization_id)
    if run.job.requested_by_id != user.pk or run.invalidated_at is not None:
        raise PermissionDenied("Synthetic pipeline access denied")
