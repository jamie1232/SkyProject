from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Department


class DepartmentModelTests(TestCase):

    def test_str_returns_department_name(self):
        d = Department(department_id=1, department_name="Test Department")
        self.assertEqual(str(d), "Test Department")

    def test_get_team_count_returns_zero_for_unknown_dept(self):
        d = Department(department_id=99999)
        self.assertEqual(d.get_team_count(), 0)

    def test_get_teams_returns_list_for_unknown_dept(self):
        d = Department(department_id=99999)
        self.assertEqual(d.get_teams(), [])

    def test_department_can_be_constructed_with_all_fields(self):
    d = Department(
        department_id=1,
        department_name="Engineering",
    )
    self.assertEqual(d.department_id, 1)
    self.assertEqual(d.department_name, "Engineering")

    def test_get_managers_returns_list_for_unknown_dept(self):
    d = Department(department_id=99999)
    self.assertEqual(d.get_managers(), [])


class OrganisationViewAuthTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_departments_redirects_when_anonymous(self):
        response = self.client.get(reverse('departments'))
        self.assertEqual(response.status_code, 302)

    def test_organisation_redirects_when_anonymous(self):
        response = self.client.get(reverse('organisation'))
        self.assertEqual(response.status_code, 302)

    def test_department_detail_redirects_when_anonymous(self):
        response = self.client.get(reverse('department_detail', kwargs={'pk': 1}))
        self.assertEqual(response.status_code, 302)


class UrlReverseTests(TestCase):
    def test_departments_url_resolves(self):
        self.assertEqual(reverse('departments'), '/departments/')

    def test_organisation_url_resolves(self):
        self.assertEqual(reverse('organisation'), '/organisation/')

    def test_department_detail_url_resolves(self):
        self.assertEqual(
            reverse('department_detail', kwargs={'pk': 5}),
            '/departments/5/'
        )
