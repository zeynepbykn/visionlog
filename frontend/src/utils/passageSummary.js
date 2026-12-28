export function formatPassageSummary(summary) {
  if (!summary) return ''
  const parts = [
    `Tamamlanan: ${summary.completed_count}`,
    `Geri dönen: ${summary.returned_count}`,
    `Belirsiz: ${summary.uncertain_count}`,
  ]
  if (summary.is_partial) parts.push('Kısmi sonuç')
  return parts.join(' · ')
}
