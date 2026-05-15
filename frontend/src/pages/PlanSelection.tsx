import { useNavigate } from 'react-router-dom'
import { Zap, Key, CheckCircle, Crown, Gift } from 'lucide-react'
import { auth } from '../lib/api'

const PLANS = [
  {
    id: 'free',
    name: 'Free',
    price: 'RM0',
    period: '/month',
    tagline: 'Get started for free',
    description: 'Try 1nexio with no commitment. 2 AI employees and 30 tasks per month, forever.',
    keyType: 'platform',
    employees: '2 AI employees',
    tasks: '30 tasks / month',
    icon: Gift,
    iconColor: 'text-slate-400',
    iconBg: 'rgba(255,255,255,0.06)',
    iconBorder: 'rgba(255,255,255,0.12)',
    badge: null,
    features: [
      '2 AI employees',
      '30 tasks per month',
      'All core features',
      '1nexio platform key included',
      'No credit card needed',
    ],
    cta: 'Start for Free',
    ctaStyle: 'border border-white/20 text-slate-300 hover:border-white/40 hover:text-white',
    popular: false,
    note: null,
  },
  {
    id: 'byok',
    name: 'BYOK',
    price: 'RM49',
    period: '/month',
    tagline: 'Bring your own key',
    description: 'Unlimited everything. Use your own Anthropic or OpenAI key — you pay AI providers directly.',
    keyType: 'own',
    employees: 'Unlimited employees',
    tasks: 'Unlimited tasks',
    icon: Key,
    iconColor: 'text-blue-400',
    iconBg: 'rgba(59,130,246,0.12)',
    iconBorder: 'rgba(59,130,246,0.25)',
    badge: null,
    features: [
      'Unlimited AI employees',
      'Unlimited tasks',
      'All features unlocked',
      'Bring your own API key',
      'You pay AI providers directly',
    ],
    cta: 'Get Started',
    ctaStyle: 'border border-blue-500/40 text-blue-300 hover:border-blue-400 hover:text-blue-200',
    popular: false,
    note: 'Payment required to activate',
  },
  {
    id: 'pro',
    name: 'Pro',
    price: 'RM99',
    period: '/month',
    tagline: 'Most popular',
    description: 'Use our managed platform key. No API setup needed. Perfect for growing businesses.',
    keyType: 'platform',
    employees: '5 AI employees',
    tasks: '200 tasks / month',
    icon: Zap,
    iconColor: 'text-accent-light',
    iconBg: 'rgba(13,148,136,0.15)',
    iconBorder: 'rgba(13,148,136,0.3)',
    badge: 'Most Popular',
    features: [
      '5 AI employees',
      '200 tasks per month',
      'All features unlocked',
      '1nexio platform key included',
      'No API setup required',
    ],
    cta: 'Get Started',
    ctaStyle: 'bg-accent text-white hover:bg-accent-light',
    popular: true,
    note: 'Payment required to activate',
  },
  {
    id: 'scale',
    name: 'Scale',
    price: 'RM299',
    period: '/month',
    tagline: 'Unlimited power',
    description: 'Maximum scale with our platform key. Built for power users and agencies.',
    keyType: 'platform',
    employees: 'Unlimited employees',
    tasks: 'Unlimited tasks',
    icon: Crown,
    iconColor: 'text-amber-400',
    iconBg: 'rgba(245,158,11,0.12)',
    iconBorder: 'rgba(245,158,11,0.25)',
    badge: null,
    features: [
      'Unlimited AI employees',
      'Unlimited tasks',
      'All features unlocked',
      '1nexio platform key included',
      'Priority processing',
      'Early access to new features',
    ],
    cta: 'Get Started',
    ctaStyle: 'bg-gradient-to-r from-amber-500 to-orange-500 text-white hover:from-amber-400 hover:to-orange-400',
    popular: false,
    note: 'Payment required to activate',
  },
]

export default function PlanSelection() {
  const navigate = useNavigate()

  async function choosePlan(planId: string) {
    localStorage.setItem('plan', planId)
    // Backend only accepts 'trial' (Free) or 'starter' (BYOK) — paid plans need Stripe
    let backendPlan: string
    if (planId === 'byok') backendPlan = 'starter'
    else backendPlan = 'trial'  // free, pro, scale all default to trial until payment
    try { await auth.updatePlan(backendPlan) } catch {}
    navigate('/companies')
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-surface px-4 py-12">
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute left-1/2 top-1/3 h-96 w-96 -translate-x-1/2 -translate-y-1/2 rounded-full bg-accent/10 blur-3xl" />
      </div>

      <div className="relative w-full max-w-5xl animate-slide-up">
        {/* Header */}
        <div className="mb-10 flex flex-col items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-accent shadow-lg shadow-accent/30">
            <Zap size={22} className="text-white" />
          </div>
          <div className="text-center">
            <h1 className="text-2xl font-bold text-white">Choose Your Plan</h1>
            <p className="mt-1.5 text-sm text-slate-500">
              Start free. Upgrade when you're ready.
            </p>
          </div>
        </div>

        {/* Plan Grid */}
        <div className="grid grid-cols-4 gap-4">
          {PLANS.map((plan) => {
            const Icon = plan.icon
            return (
              <div key={plan.id} className="relative flex flex-col">
                {plan.badge && (
                  <div className="absolute -top-3 left-1/2 z-10 -translate-x-1/2">
                    <span className="whitespace-nowrap rounded-full bg-accent px-3 py-1 text-xs font-semibold text-white">
                      {plan.badge}
                    </span>
                  </div>
                )}

                <button
                  onClick={() => choosePlan(plan.id)}
                  className={`card group flex flex-col gap-4 p-5 text-left transition-all h-full ${
                    plan.popular
                      ? 'hover:border-accent/50 hover:bg-accent/5'
                      : plan.id === 'scale'
                      ? 'hover:border-amber-500/30 hover:bg-amber-500/5'
                      : plan.id === 'byok'
                      ? 'hover:border-blue-500/30 hover:bg-blue-500/5'
                      : 'hover:border-white/15 hover:bg-white/3'
                  }`}
                  style={plan.popular ? { borderColor: 'rgba(13,148,136,0.3)' } : {}}
                >
                  {/* Icon + key type */}
                  <div className="flex items-center justify-between">
                    <div className="flex h-9 w-9 items-center justify-center rounded-xl"
                         style={{ background: plan.iconBg, border: `1px solid ${plan.iconBorder}` }}>
                      <Icon size={16} className={plan.iconColor} />
                    </div>
                    <span className="text-xs font-medium"
                          style={{
                            color: plan.popular ? '#14b8a6'
                                 : plan.id === 'scale' ? '#f59e0b'
                                 : plan.id === 'byok' ? '#60a5fa'
                                 : '#64748b'
                          }}>
                      {plan.keyType === 'platform' ? '🔑 Platform key' : '🔧 Own key'}
                    </span>
                  </div>

                  {/* Name + Price */}
                  <div>
                    <h2 className="text-sm font-semibold text-slate-400">{plan.name}</h2>
                    <div className="mt-0.5 flex items-baseline gap-1">
                      <span className="text-2xl font-bold text-white">{plan.price}</span>
                      <span className="text-xs text-slate-500">{plan.period}</span>
                    </div>
                    <p className="mt-1 text-xs text-slate-500">{plan.description}</p>
                  </div>

                  {/* Limits */}
                  <div className="rounded-lg p-3" style={{ background: 'rgba(255,255,255,0.04)' }}>
                    <p className="text-xs font-medium text-slate-300">{plan.employees}</p>
                    <p className="mt-0.5 text-xs text-slate-500">{plan.tasks}</p>
                  </div>

                  {/* Features */}
                  <ul className="flex flex-col gap-1.5">
                    {plan.features.map(f => (
                      <li key={f} className="flex items-start gap-2 text-xs text-slate-400">
                        <CheckCircle size={11} className={`shrink-0 mt-0.5 ${
                          plan.popular ? 'text-accent-light'
                          : plan.id === 'scale' ? 'text-amber-400'
                          : plan.id === 'byok' ? 'text-blue-400'
                          : 'text-slate-600'
                        }`} />
                        {f}
                      </li>
                    ))}
                  </ul>

                  {/* CTA */}
                  <div className={`mt-auto rounded-xl py-2 text-center text-sm font-medium transition-all ${plan.ctaStyle}`}>
                    {plan.cta}
                  </div>

                  {plan.note && (
                    <p className="text-center text-xs text-slate-600 -mt-2">{plan.note}</p>
                  )}
                </button>
              </div>
            )
          })}
        </div>

        <p className="mt-6 text-center text-xs text-slate-600">
          Upgrade or cancel anytime · Free plan never expires · No credit card for Free or BYOK
        </p>
      </div>
    </div>
  )
}
