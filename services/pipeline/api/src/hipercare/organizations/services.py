from __future__ import annotations

from dataclasses import dataclass

from django.db import transaction

from .models import CareLocation, Department, Facility, Organization


@dataclass(frozen=True, slots=True)
class ImplicitCareStructure:
    facility: Facility
    department: Department
    location: CareLocation


@transaction.atomic
def ensure_implicit_care_structure(organization: Organization) -> ImplicitCareStructure:
    """Create stable hidden hierarchy records for a solo/small-clinic deployment."""
    facility, _ = Facility.objects.get_or_create(
        organization=organization,
        code="default",
        defaults={"name": "Default facility", "is_implicit": True},
    )
    department, _ = Department.objects.get_or_create(
        organization=organization,
        facility=facility,
        code="default",
        defaults={"name": "Default service", "is_implicit": True},
    )
    location, _ = CareLocation.objects.get_or_create(
        organization=organization,
        facility=facility,
        code="default",
        defaults={
            "department": department,
            "name": "Default care location",
            "kind": CareLocation.Kind.CLINIC,
            "is_implicit": True,
        },
    )
    return ImplicitCareStructure(
        facility=facility,
        department=department,
        location=location,
    )
