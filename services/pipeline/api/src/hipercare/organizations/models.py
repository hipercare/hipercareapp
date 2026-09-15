from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from hipercare.common.models import UUIDTimeStampedModel


class Organization(UUIDTimeStampedModel):
    slug = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.slug


class Facility(UUIDTimeStampedModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="facilities"
    )
    code = models.SlugField(max_length=80)
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    effective_from = models.DateField(null=True, blank=True)
    effective_until = models.DateField(null=True, blank=True)
    is_implicit = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"], name="organization_facility_code_uniq"
            )
        ]

    def clean(self) -> None:
        if (
            self.effective_from
            and self.effective_until
            and self.effective_until < self.effective_from
        ):
            raise ValidationError("Facility effective dates are invalid")

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class Department(UUIDTimeStampedModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="departments"
    )
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT, related_name="departments")
    code = models.SlugField(max_length=80)
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    is_implicit = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["facility", "code"], name="facility_department_code_uniq"
            )
        ]

    def clean(self) -> None:
        if self.facility_id and self.facility.organization_id != self.organization_id:
            raise ValidationError("Department and facility organizations must match")

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class CareLocation(UUIDTimeStampedModel):
    class Kind(models.TextChoices):
        CLINIC = "clinic", "Clinic"
        WARD = "ward", "Ward"
        ROOM = "room", "Room"
        BED = "bed", "Bed"
        VIRTUAL = "virtual", "Virtual"

    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="care_locations"
    )
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT, related_name="care_locations")
    department = models.ForeignKey(
        Department,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="care_locations",
    )
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    code = models.SlugField(max_length=80)
    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    is_active = models.BooleanField(default=True)
    is_implicit = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["facility", "code"], name="facility_care_location_code_uniq"
            )
        ]

    def clean(self) -> None:
        if self.facility_id and self.facility.organization_id != self.organization_id:
            raise ValidationError("Care location and facility organizations must match")
        if self.department_id:
            if self.department.organization_id != self.organization_id:
                raise ValidationError("Care location and department organizations must match")
            if self.department.facility_id != self.facility_id:
                raise ValidationError("Care location and department facilities must match")
        if self.parent_id:
            if self.parent_id == self.id:
                raise ValidationError("A care location cannot be its own parent")
            if self.parent.organization_id != self.organization_id:
                raise ValidationError("Parent care location organization must match")
            if self.parent.facility_id != self.facility_id:
                raise ValidationError("Parent care location facility must match")

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class Membership(UUIDTimeStampedModel):
    class Role(models.TextChoices):
        PHYSICIAN = "physician", "Physician"
        NURSE = "nurse", "Nurse"
        REVIEWER = "reviewer", "Reviewer"
        ADMINISTRATOR = "administrator", "Administrator"
        PATIENT = "patient", "Patient"

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hipercare_memberships",
    )
    role = models.CharField(max_length=24, choices=Role.choices)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user", "role"],
                name="organization_user_role_uniq",
            )
        ]
