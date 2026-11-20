import { BrowserRouter, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { PrivateRoute } from './PrivateRoute';

// Pages
import Login from '../pages/Login/Login';
import Profile from '../pages/Profile/Profile';
import Schedule from '../pages/Schedule/Schedule';
import Grades from '../pages/Grades/Grades';
import GradeDetails from '../pages/GradeDetails/GradeDetails';
import Requests from '../pages/Requests/Requests';
import NewRequest from '../pages/NewRequest/NewRequest';
import Notifications from '../pages/Notifications/Notifications';
import News from '../pages/News/News';

// Components
import MainLayout from '../components/layout/MainLayout/MainLayout';

export const AppRoutes = () => {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<Login />} />

        {/* Protected routes */}
        <Route
          path="/"
          element={
            <PrivateRoute>
              <MainLayout>
                <Outlet />
              </MainLayout>
            </PrivateRoute>
          }
        >
          <Route index element={<Navigate to="/schedule" replace />} />
          <Route path="profile" element={<Profile />} />
          <Route path="schedule" element={<Schedule />} />
          <Route path="grades" element={<Grades />} />
          <Route path="grades/:id" element={<GradeDetails />} />
          <Route path="requests" element={<Requests />} />
          <Route path="requests/new" element={<NewRequest />} />
          <Route path="notifications" element={<Notifications />} />
          <Route path="news" element={<News />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};
