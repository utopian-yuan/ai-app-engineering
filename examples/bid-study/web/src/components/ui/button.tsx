import { Slot } from '@radix-ui/react-slot'
import { cva, type VariantProps } from 'class-variance-authority'
import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import type { ComponentProps } from 'react'

// 第 8 章。按 shadcn/ui 的源码组件方式维护变体、组合和默认行为。
const style = cva(
  'inline-flex items-center justify-center gap-2 rounded-lg px-3.5 py-2.5 text-sm font-medium transition-colors disabled:opacity-55 disabled:cursor-not-allowed',
  {
    variants: {
      variant: {
        primary: 'bg-teal-800 text-white hover:bg-teal-900',
        outline: 'border border-slate-300 bg-white text-slate-800 hover:bg-slate-100',
        ghost: 'text-teal-800 hover:bg-teal-50',
      },
    },
    defaultVariants: { variant: 'primary' },
  },
)
type Props = ComponentProps<'button'> & VariantProps<typeof style> & { asChild?: boolean }
export function Button({ variant, className, asChild, type = 'button', ...props }: Props) {
  const Tag = asChild ? Slot : 'button'
  return (
    <Tag
      {...(asChild ? {} : { type })}
      className={twMerge(clsx(style({ variant }), className))}
      {...props}
    />
  )
}
