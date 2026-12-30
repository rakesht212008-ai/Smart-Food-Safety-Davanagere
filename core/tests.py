from django.contrib.auth.models import Group, User
from django.test import TestCase
from .models import Ward, Business, Inspection, Licence
from .roles import OFFICER, INSPECTOR


class OfficerFlowTests(TestCase):
    def make(self, name, role=None):
        user = User.objects.create_user(name, password='pw-12345')
        if role:
            user.groups.add(Group.objects.get_or_create(name=role)[0])
        return user

    def setUp(self):
        self.officer = self.make('officer', OFFICER)
        self.inspector = self.make('inspector', INSPECTOR)
        self.public = self.make('public')
        self.ward = Ward.objects.create(number=1)

    def business(self):
        return Business.objects.create(name='Test Hotel', owner='A', ward=self.ward, address='X')

    def test_officer_login_and_access(self):
        bad = self.client.post('/officer/login/', {'username': 'public', 'password': 'pw-12345'})
        self.assertContains(bad, 'not a Food Officer')
        good = self.client.post('/officer/login/', {'username': 'officer', 'password': 'pw-12345'})
        self.assertRedirects(good, '/officer/')
        self.client.force_login(self.public)
        for url in ['/officer/', '/officer/wards/', '/officer/schedule/', '/inspections/']:
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_full_inspection_flow(self):
        business = self.business()
        self.assertEqual(self.officer.notifications.count(), 1)
        self.client.force_login(self.officer)
        data = {'business': business.pk, 'inspector': self.inspector.pk, 'scheduled_for': '2027-01-05'}
        self.assertContains(self.client.post('/officer/schedule/', data), 'not assigned')
        self.client.post('/officer/wards/', {'ward': self.ward.pk, 'inspectors': [self.inspector.pk]})
        self.client.post('/officer/schedule/', data)
        item = Inspection.objects.get()
        self.assertEqual(self.inspector.notifications.count(), 2)
        self.client.force_login(self.inspector)
        url = f'/inspections/{item.pk}/'
        self.assertContains(self.client.post(url, {'outcome': 'fail'}), 'action required')
        self.client.post(url, {'outcome': 'fail', 'action_required': 'Clean kitchen', 'remarks': 'ಸ್ವಚ್ಛತೆ'})
        self.assertEqual(self.officer.notifications.count(), 2)
        self.assertContains(self.client.get(url), 'ಸ್ವಚ್ಛತೆ')
        self.client.force_login(self.officer)
        self.assertContains(self.client.get('/officer/'), 'View report')
        self.assertContains(self.client.get('/notifications/'), 'Inspection report')

    def test_public_cannot_self_verify(self):
        business = self.business()
        self.client.force_login(self.public)
        self.client.post('/licence/add/', {'business': business.pk, 'licence_type': 'fssai', 'status': 'verified'})
        licence = Licence.objects.get()
        self.assertEqual(licence.status, 'pending')
        self.assertEqual(self.client.post(f'/officer/review/licence/{licence.pk}/', {'status': 'verified'}).status_code, 403)
        self.client.force_login(self.officer)
        self.client.post(f'/officer/review/licence/{licence.pk}/', {'status': 'verified'})
        licence.refresh_from_db()
        self.assertEqual(licence.status, 'verified')
