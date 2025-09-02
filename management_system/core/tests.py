from django.test import TestCase
from django.urls import reverse
from .models import User, Company, Contractor, Worker, Department, Work

class ModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Engineering")
        self.company_user = User.objects.create_user(username="comp1", password="pass", user_type="company")
        self.company = Company.objects.create(user=self.company_user)
        self.contractor_user = User.objects.create_user(username="cont1", password="pass", user_type="contractor")
        self.contractor = Contractor.objects.create(user=self.contractor_user, company=self.company)
        self.worker_user = User.objects.create_user(username="worker1", password="pass", user_type="worker")
        self.worker = Worker.objects.create(
            user=self.worker_user,
            company=self.company,
            contractor=self.contractor,
            name="Worker One",
            role="Electrician",
            department=self.department,
            status="active"
        )
        self.work = Work.objects.create(
            name="Install Wiring",
            department=self.department,
            contractor=self.contractor,
            company=self.company,
            status="pending"
        )

    def test_worker_str(self):
        self.assertEqual(str(self.worker), "Worker One")

    def test_company_str(self):
        self.assertEqual(str(self.company), "comp1")

    def test_contract_has_missing_fields(self):
        self.worker.role = ""
        self.assertTrue(self.worker.has_missing_fields())

    def test_work_str(self):
        self.assertEqual(str(self.work), "Install Wiring")

class ViewTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="HR")
        self.company_user = User.objects.create_user(username="comp2", password="pass", user_type="company")
        self.company = Company.objects.create(user=self.company_user)
        self.client.login(username="comp2", password="pass")

    def test_company_dashboard_access(self):
        url = reverse('company_dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/company_dashboard.html')

    def test_export_workers_forbidden_for_non_company(self):
        worker_user = User.objects.create_user(username="worker2", password="pass", user_type="worker")
        self.client.login(username="worker2", password="pass")
        url = reverse('export_workers')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_register_view_get(self):
        url = reverse('register')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/register.html')
