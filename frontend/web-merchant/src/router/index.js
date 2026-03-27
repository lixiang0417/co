import { createRouter, createWebHashHistory } from 'vue-router';
import { getWebSession } from '../utils/auth';

const LoginView = () => import('../views/LoginView.vue');
const LayoutView = () => import('../views/LayoutView.vue');
const DashboardView = () => import('../views/DashboardView.vue');
const ProductListView = () => import('../views/ProductListView.vue');
const ConversationListView = () => import('../views/ConversationListView.vue');
const ConversationDetailView = () => import('../views/ConversationDetailView.vue');
const TicketListView = () => import('../views/TicketListView.vue');
const TicketDetailView = () => import('../views/TicketDetailView.vue');
const QuoteListView = () => import('../views/QuoteListView.vue');
const QuoteGeneratorView = () => import('../views/QuoteGeneratorView.vue');
const KnowledgeBaseView = () => import('../views/KnowledgeBaseView.vue');

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    {
      path: '/',
      component: LayoutView,
      children: [
        { path: '', redirect: '/dashboard' },
        { path: '/dashboard', name: 'dashboard', component: DashboardView },
        { path: '/products', name: 'products', component: ProductListView },
        { path: '/conversations', name: 'conversations', component: ConversationListView },
        { path: '/conversations/:id', name: 'conversation-detail', component: ConversationDetailView },
        { path: '/tickets', name: 'tickets', component: TicketListView },
        { path: '/tickets/:id', name: 'ticket-detail', component: TicketDetailView },
        { path: '/quotes', name: 'quotes', component: QuoteListView },
        { path: '/quotes/editor', name: 'quote-editor', component: QuoteGeneratorView },
        { path: '/kb', name: 'kb', component: KnowledgeBaseView },
      ],
    },
  ],
});

router.beforeEach((to) => {
  const session = getWebSession();

  if (to.path !== '/login' && !session) {
    return '/login';
  }

  if (to.path === '/login' && session) {
    return '/dashboard';
  }

  return true;
});

export default router;
