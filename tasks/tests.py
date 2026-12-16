from django.test import TestCase
from django.contrib.auth.models import User
from .models import Task


class TaskModelTest(TestCase):
    def test_create_task(self):
        user = User.objects.create_user(
            username='testuser',
            password='testpassword123'
        )

        task = Task.objects.create(
            user=user,
            title='Купить молоко'
        )

        self.assertEqual(task.title, 'Купить молоко')
        self.assertEqual(task.user, user)
        self.assertFalse(task.completed)

    def test_user_cannot_access_another_users_task(self):
        user1 = User.objects.create_user(username='user1', password='password123')

        user2 = User.objects.create_user(username='user2', password='password123')

        task = Task.objects.create(
            user=user1,
            title='Личная задача'
        )

        self.assertFalse(
            Task.objects.filter(id=task.id, user=user2).exists()
        )

class TaskAccessTest(TestCase):
    def test_unauthorized_user_cannot_access_tasks(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/login/?next=/')

    def test_user_can_login(self):
        User.objects.create_user(
            username='testuser',
            password='password123'
        )

        response = self.client.post('/login/', {
            'username': 'testuser',
            'password': 'password123'
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/')

    def test_user_can_logout(self):
        user = User.objects.create_user(
            username='testuser',
            password='password123'
        )

        self.client.force_login(user)

        response = self.client.post('/logout/')

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/login/')

        response = self.client.get('/')

        self.assertRedirects(response, '/login/?next=/')

    def test_user_cannot_delete_another_users_task(self):
        user1 = User.objects.create_user(
            username='user1',
            password='password123'
        )

        user2 = User.objects.create_user(
            username='user2',
            password='password123'
        )

        task = Task.objects.create(
            user=user1,
            title='Личная задача'
        )

        self.client.force_login(user2)

        response = self.client.post(f'/delete/{task.id}/')

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    def test_user_cannot_update_another_users_task(self):
        user1 = User.objects.create_user(
            username='user1',
            password='password123'
        )
        user2 = User.objects.create_user(
            username='user2',
            password='password123'
        )

        task = Task.objects.create(
            user=user1,
            title='Старое название'
        )

        self.client.force_login(user2)

        response = self.client.post(
            f'/update/{task.id}/',
            {'title': 'Новое название'}
        )

        self.assertEqual(response.status_code, 404)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Старое название')

    def test_user_cannot_complete_another_users_task(self):
        user1 = User.objects.create_user(
            username='user1',
            password='password123'
        )

        user2 = User.objects.create_user(
            username='user2',
            password='password123'
        )

        task = Task.objects.create(
            user=user1,
            title='Личная задача',
            completed=False
        )

        self.client.force_login(user2)

        response = self.client.post(f'/complete/{task.id}/')

        self.assertEqual(response.status_code, 404)

        task.refresh_from_db()
        self.assertFalse(task.completed)

    def test_user_cannot_restore_another_users_task(self):
        user1 = User.objects.create_user(username='user1', password='password123')

        user2 = User.objects.create_user(username='user2', password='password123')

        task = Task.objects.create(
            user=user1,
            title='Личная задача',
            completed=True
        )

        self.client.force_login(user2)

        response = self.client.post(f'/restore/{task.id}/')

        self.assertEqual(response.status_code, 404)

        task.refresh_from_db()
        self.assertTrue(task.completed)

    def test_user_can_register(self):
        response = self.client.post('/register/', {
            'username': 'newuser',
            'password': '12345678'
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

        user = User.objects.get(username='newuser')
        self.assertTrue(user.check_password('12345678'))

    def test_registration_with_short_username(self):
        response = self.client.post('/register/', {
            'username': 'abc',
            'password': '12345678'
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='abc').exists())

    def test_registration_with_invalid_password(self):
        response = self.client.post('/register/', {
            'username': 'newuser',
            'password': 'abcdefgh'
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_registration_with_existing_username(self):
        User.objects.create_user(
            username='existing',
            password='12345678'
        )

        response = self.client.post('/register/', {
            'username': 'existing',
            'password': '12345678'
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            User.objects.filter(username='existing').count(),
            1
        )

    def test_search_tasks(self):
        user = User.objects.create_user(
            username='searchuser',
            password='password123'
        )

        Task.objects.create(user=user, title='Купить молоко')
        Task.objects.create(user=user, title='Выучить Python')
        Task.objects.create(user=user, title='Купить хлеб')

        self.client.force_login(user)

        response = self.client.get('/?search=Купить')

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, 'Купить молоко')
        self.assertContains(response, 'Купить хлеб')
        self.assertNotContains(response, 'Выучить Python')

    def test_sort_tasks_by_title(self):
        user = User.objects.create_user(
            username='sortuser',
            password='password123'
        )

        Task.objects.create(user=user, title='Яблоко')
        Task.objects.create(user=user, title='Апельсин')
        Task.objects.create(user=user, title='Банан')

        self.client.force_login(user)

        response = self.client.get('/?sort=title')

        self.assertEqual(response.status_code, 200)

        tasks = list(response.context['page_obj'].object_list)

        self.assertEqual(
            [task.title for task in tasks],
            ['Апельсин', 'Банан', 'Яблоко']
        )

    def test_sort_tasks_by_newest(self):
        user = User.objects.create_user(
            username='dateuser',
            password='password123'
        )

        old_task = Task.objects.create(
            user=user,
            title='Старая задача'
        )

        new_task = Task.objects.create(
            user=user,
            title='Новая задача'
        )

        self.client.force_login(user)

        response = self.client.get('/?sort=new')

        tasks = list(response.context['page_obj'].object_list)

        self.assertEqual(tasks[0], new_task)
        self.assertEqual(tasks[1], old_task)

    def test_sort_tasks_by_oldest(self):
        user = User.objects.create_user(
            username='olduser',
            password='password123'
        )

        old_task = Task.objects.create(user=user, title='Старая задача')
        new_task = Task.objects.create(user=user, title='Новая задача')

        self.client.force_login(user)

        response = self.client.get('/?sort=old')

        tasks = list(response.context['page_obj'].object_list)

        self.assertEqual(tasks[0], old_task)
        self.assertEqual(tasks[1], new_task)

    def test_task_pagination(self):
        user = User.objects.create_user(
            username='pageuser',
            password='password123'
        )

        for i in range(12):
            Task.objects.create(
                user=user,
                title=f'Задача {i}'
            )

        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 5)
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 3)

    def test_task_statistics(self):
        user = User.objects.create_user(
            username='statsuser',
            password='password123'
        )

        Task.objects.create(user=user, title='Задача 1', completed=True)
        Task.objects.create(user=user, title='Задача 2', completed=True)
        Task.objects.create(user=user, title='Задача 3', completed=False)

        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.context['total_tasks'], 3)
        self.assertEqual(response.context['completed_count'], 2)
        self.assertEqual(response.context['active_count'], 1)

    def test_empty_task_list(self):
        user = User.objects.create_user(
            username='emptyuser',
            password='password123'
        )

        self.client.force_login(user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 0)
        self.assertEqual(response.context['total_tasks'], 0)

    def test_invalid_page_number(self):
        user = User.objects.create_user(
            username='pageuser',
            password='password123'
        )

        for i in range(12):
            Task.objects.create(user=user, title=f'Задача {i}')

        self.client.force_login(user)

        response = self.client.get('/?page=999')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].number, 3)

        response = self.client.get('/?page=-5')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].number, 3)

    def test_search_only_returns_own_tasks(self):
        user1 = User.objects.create_user(username='user1', password='password123')
        user2 = User.objects.create_user(username='user2', password='password123')

        Task.objects.create(user=user1, title='Купить молоко')
        Task.objects.create(user=user2, title='Купить хлеб')

        self.client.force_login(user1)

        response = self.client.get('/?search=Купить')

        self.assertContains(response, 'Купить молоко')
        self.assertNotContains(response, 'Купить хлеб')

    def test_cannot_create_empty_task(self):
        user = User.objects.create_user(
            username='emptytaskuser',
            password='password123'
        )

        self.client.force_login(user)

        response = self.client.post('/add/', {
            'title': ' '
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Task.objects.filter(user=user).count(), 0)

    def test_user_can_restore_own_task(self):
        user = User.objects.create_user(
            username='restoreuser',
            password='password123'
        )

        task = Task.objects.create(
            user=user,
            title='Моя задача',
            completed=True
        )

        self.client.force_login(user)

        response = self.client.post(f'/restore/{task.id}/')

        self.assertEqual(response.status_code, 302)

        task.refresh_from_db()
        self.assertFalse(task.completed)

    def test_cannot_create_task_with_long_title(self):
        user = User.objects.create_user(
            username='longuser',
            password='password123'
        )

        self.client.force_login(user)

        response = self.client.post('/add/', {
            'title': 'А' * 201
        })

        self.assertEqual(Task.objects.filter(user=user).count(), 0)

    def test_cannot_delete_task_with_get(self):
        user = User.objects.create_user(
            username='getuser',
            password='password123'
        )
        task = Task.objects.create(
            user=user,
            title='Тестовая задача'
        )

        self.client.force_login(user)

        response = self.client.get(f'/delete/{task.id}/')

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    def test_cannot_complete_task_with_get(self):
        user = User.objects.create_user(username='getcomplete', password='password123')
        task = Task.objects.create(user=user, title='Тест')

        self.client.force_login(user)
        self.client.get(f'/complete/{task.id}/')

        task.refresh_from_db()
        self.assertFalse(task.completed)


    def test_cannot_restore_task_with_get(self):
        user = User.objects.create_user(username='getrestore', password='password123')
        task = Task.objects.create(user=user, title='Тест', completed=True)

        self.client.force_login(user)
        self.client.get(f'/restore/{task.id}/')

        task.refresh_from_db()
        self.assertTrue(task.completed)


    def test_cannot_update_task_with_get(self):
        user = User.objects.create_user(username='getupdate', password='password123')
        task = Task.objects.create(user=user, title='Старое название')

        self.client.force_login(user)
        self.client.get(f'/update/{task.id}/')

        task.refresh_from_db()
        self.assertEqual(task.title, 'Старое название')

    def test_user_can_add_task(self):
        user = User.objects.create_user(
            username='danil',
            password='12345678'
        )

        self.client.force_login(user)

        response = self.client.post('/add/', {
            'title': 'Купить молоко'
        })

        self.assertEqual(response.status_code, 302)

        task = Task.objects.get(title='Купить молоко')

        self.assertEqual(task.user, user)
        self.assertFalse(task.completed)

    def test_user_can_update_own_task(self):
        user = User.objects.create_user(
            username='danil',
            password='12345678'
        )

        task = Task.objects.create(
            user=user,
            title='Старая задача'
        )

        self.client.force_login(user)

        response = self.client.post(f'/update/{task.id}/', {
            'title': 'Новая задача'
        })

        self.assertEqual(response.status_code, 302)

        task.refresh_from_db()

        self.assertEqual(task.title, 'Новая задача')
        self.assertEqual(task.user, user)

    def test_stats_only_count_own_tasks(self):
        danil = User.objects.create_user(
            username='danil',
            password='12345678'
        )

        kairat = User.objects.create_user(
            username='kairat',
            password='12345678'
        )

        Task.objects.create(
            user=danil,
            title='Задача Данила',
            completed=False
        )

        Task.objects.create(
            user=danil,
            title='Выполненная задача',
            completed=True
        )

        Task.objects.create(
            user=kairat,
            title='Задача Кайрата',
            completed=False
        )

        self.client.force_login(danil)

        response = self.client.get('/')

        self.assertEqual(response.context['total_tasks'], 2)
        self.assertEqual(response.context['active_count'], 1)
        self.assertEqual(response.context['completed_count'], 1)

    def test_search_and_sort_together(self):
        user = User.objects.create_user(
            username='danil',
            password='12345678'
        )

        Task.objects.create(user=user, title='Купить хлеб')
        Task.objects.create(user=user, title='Купить молоко')
        Task.objects.create(user=user, title='Убраться дома')

        self.client.force_login(user)

        response = self.client.get('/', {
            'search': 'Купить',
            'sort': 'title'
        })

        tasks = list(response.context['page_obj'])

        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].title, 'Купить молоко')
        self.assertEqual(tasks[1].title, 'Купить хлеб')