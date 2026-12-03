// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// An icon for each kind of Marketplace listing. Written out in full so Tailwind finds the
// icon classes in the source; keep in step with the listing_type options in the desk.
const ICONS = {
  Housing: 'lucide-house',
  Vehicle: 'lucide-car',
  'Medical Care': 'lucide-stethoscope',
  Counseling: 'lucide-messages-square',
  Retreat: 'lucide-trees',
  'Books and Media': 'lucide-book-open',
  Supplies: 'lucide-package-open',
  'Food Pantry': 'lucide-apple',
  'Donation Center': 'lucide-package',
  Campground: 'lucide-tent',
  'Other Resource': 'lucide-tag',
}

export const typeIcon = (type) => ICONS[type] || 'lucide-tag'
