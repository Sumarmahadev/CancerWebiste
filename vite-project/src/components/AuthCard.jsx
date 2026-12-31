export default function AuthCard({ title, children }) {
  return (
    <main className="min-h-screen bg-pink-50 px-4 pt-24 pb-12">
      <div className="mx-auto max-w-md bg-white rounded-2xl shadow-xl p-8">
        <h1 className="text-3xl font-bold text-pink-700 mb-6 text-center">{title}</h1>
        {children}
      </div>
    </main>
  )
}