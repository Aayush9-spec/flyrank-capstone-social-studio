import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import DashboardLayout from './layouts/DashboardLayout'

import Dashboard from './pages/Dashboard'
import ContentLibrary from './pages/ContentLibrary'
import CampaignStudio from './pages/CampaignStudio'
import Review from './pages/Review'
import Scheduler from './pages/Scheduler'
import PublishingHistory from './pages/PublishingHistory'
import Settings from './pages/Settings'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="content" element={<ContentLibrary />} />
          <Route path="campaigns" element={<CampaignStudio />} />
          <Route path="review" element={<Review />} />
          <Route path="scheduler" element={<Scheduler />} />
          <Route path="history" element={<PublishingHistory />} />
          <Route path="settings" element={<Settings />} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
