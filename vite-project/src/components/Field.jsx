export default function Field({ label, as = 'input', ...props }) {
  const Tag = as
  return (
    <label className="block text-left text-sm font-semibold text-gray-700">
      {label}
      <Tag className="field mt-1 font-normal" {...props} />
    </label>
  )
}