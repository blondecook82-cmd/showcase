from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from core.models import TypeOfProject, Technology, Project

User = get_user_model()


class UserModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="yali",
            password="password123",
            bio="dev",
            telephone="0102030405",
            github="https://github.com/yali",
            linkedin="https://linkedin.com/yali"
        )

    def test_user_creation(self):
        self.assertEqual(self.user.username, "yali")
        self.assertEqual(self.user.location, "Côte d'Ivoire")

    def test_str(self):
        self.assertEqual(str(self.user), "yali")


class TypeOfProjectModelTest(TestCase):

    def setUp(self):
        self.type_project = TypeOfProject.objects.create(name="Web")

    def test_creation(self):
        self.assertEqual(self.type_project.name, "Web")

    def test_str(self):
        self.assertEqual(str(self.type_project), "Web")


class TechnologyModelTest(TestCase):

    def setUp(self):
        self.tech = Technology.objects.create(name="Django")

    def test_creation(self):
        self.assertEqual(self.tech.name, "Django")

    def test_str(self):
        self.assertEqual(str(self.tech), "Django")


class ProjectModelTest(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="author",
            password="password",
            bio="dev",
            telephone="0102030405"
        )

        self.type_project = TypeOfProject.objects.create(name="Web")

        self.tech1 = Technology.objects.create(name="React")
        self.tech2 = Technology.objects.create(name="Django")

        self.project = Project.objects.create(
            author=self.user,
            type_p=self.type_project,
            name="Portfolio",
            summary="Mon portfolio",
            content="Application portfolio",
            prod_url="https://example.com",
            github_url="https://github.com/test"
        )

        self.project.technology.set([self.tech1, self.tech2])

    def test_project_creation(self):
        self.assertEqual(self.project.name, "Portfolio")
        self.assertEqual(self.project.author.username, "author")

    def test_project_default_state(self):
        self.assertEqual(self.project.p_state, "PEND")

    def test_many_to_many_technology(self):
        self.assertEqual(self.project.technology.count(), 2)

    def test_str(self):
        expected = f"Project {self.project.name} added by {self.user.username}"
        self.assertEqual(str(self.project), expected)

    '''def test_get_absolute_url(self):
        url = self.project.get_absolute_url()
        expected = reverse("proj_detail", kwargs={"slug": self.project.slug})
        self.assertEqual(url, expected)'''

    def test_ordering(self):

        project2 = Project.objects.create(
            author=self.user,
            type_p=self.type_project,
            name="Second",
            summary="Résumé",
            content="Content"
        )

        projects = Project.objects.all()

        self.assertEqual(projects.first(), project2)

    def test_save_calls_full_clean(self):

        project = Project(
            author=self.user,
            type_p=self.type_project,
            name="Test",
            summary="Test",
            content="Content",
            prod_url="https://example.com"
        )

        project.save()

        self.assertTrue(project.prod_url.startswith("https://"))