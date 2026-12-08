import { createRouter, createWebHistory } from 'vue-router'

import ArticlePage from '../pages/ArticlePage.vue';
import HomePage from '../pages/HomePage.vue';
import LoginPage from '../pages/LoginPage.vue';
import NotFoundPage from '../pages/NotFoundPage.vue';
import ProfilePage from '../pages/ProfilePage.vue';
import SignupPage from '../pages/SignupPage.vue';
import { useAuthStore } from '../stores/auth';

declare module 'vue-router' {
    interface RouteMeta {
        title?: string;
        requiresAuth?: boolean;
        guestOnly?: boolean;
    }
}

let base = (import.meta.env.MODE == 'development') ? import.meta.env.BASE_URL : ''

const router = createRouter({
    history: createWebHistory(base),
    routes: [
        { path: '/', name: 'home', component: HomePage, meta: { title: 'Latest News' } },
        { path: '/articles/:id(\\d+)/', name: 'article', component: ArticlePage, props: (route) => ({ id: Number(route.params.id) }), meta: { title: 'Article' } },
        { path: '/login/', name: 'login', component: LoginPage, meta: { title: 'Log In', guestOnly: true } },
        { path: '/signup/', name: 'signup', component: SignupPage, meta: { title: 'Sign Up', guestOnly: true } },
        { path: '/profile/', name: 'profile', component: ProfilePage, meta: { title: 'My Profile', requiresAuth: true } },
        { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundPage, meta: { title: 'Page not found' } },
    ],
    scrollBehavior(_to, _from, savedPosition) {
        return savedPosition ?? { top: 0 };
    },
})

router.beforeEach(async (to) => {
    const auth = useAuthStore();
    if (!auth.loaded) {
        try {
            await auth.fetchCurrentUser();
        } catch {
        }
    }
    if (to.meta.requiresAuth && !auth.isLoggedIn) {
        return { name: 'login', query: { redirect: to.fullPath } };
    }
    if (to.meta.guestOnly && auth.isLoggedIn) {
        return { name: 'profile' };
    }
    return true;
})

router.afterEach((to) => {
    document.title = to.meta.title ? `${to.meta.title} | News37` : 'News37';
})

export default router