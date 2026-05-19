import Link from "next/link";

const links = [
  { href: "/", label: "Overview" },
  { href: "/experiments", label: "Experiments" },
  { href: "/registry", label: "Registry" },
  { href: "/deploy", label: "Deploy" },
  { href: "/metrics", label: "Metrics" },
  { href: "/eval", label: "Eval" },
  { href: "/logs", label: "Logs" },
];

export function Nav() {
  return (
    <nav className="border-b border-foundry-border px-6 py-3 flex gap-6 text-sm font-mono">
      <span className="text-foundry-accent font-bold mr-4">FOUNDRY</span>
      {links.map((l) => (
        <Link key={l.href} href={l.href} className="text-gray-400 hover:text-white">
          {l.label}
        </Link>
      ))}
    </nav>
  );
}
