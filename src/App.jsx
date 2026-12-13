import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { AuthProvider, useAuth } from './context/AuthContext';
import Layout from './components/Layout';
import { LoadingPulse } from './components/CyberUI';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import MentorPage from './pages/MentorPage';
import DigitalTwinPage from './pages/DigitalTwinPage';
import SkillGraphPage from './pages/SkillGraphPage';
import ResumePage from './pages/ResumePage';
import JobMatchPage from './pages/JobMatchPage';
import CareersPage from './pages/CareersPage';
import JobsLivePage from './pages/JobsLivePage';
import RoadmapPage from './pages/RoadmapPage';
import InterviewPage from './pages/InterviewPage';
import ProjectsPage from './pages/ProjectsPage';
import AnalyticsPage from './pages/AnalyticsPage';
import GamificationPage from './pages/GamificationPage';
import ProfilePage from './pages/ProfilePage';

function AppShell() {
  const { user, loading } = useAuth();
  const [activePage, setActivePage] = useState('dashboard');

  if (loading) {
    return (
      <div className="min-h-screen cyber-grid-bg flex items-center justify-center p-6">
        <LoadingPulse text="Initializing SkillBridge AI Command Center..." />
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return <DashboardPage onNavigate={setActivePage} />;
      case 'mentor':
        return <MentorPage />;
      case 'digital-twin':
        return <DigitalTwinPage />;
      case 'skill-graph':
        return <SkillGraphPage />;
      case 'resume':
        return <ResumePage />;
      case 'job-match':
        return <JobMatchPage />;
      case 'careers':
        return <CareersPage />;
      case 'jobs-live':
        return <JobsLivePage />;
      case 'roadmap':
        return <RoadmapPage />;
      case 'interview':
        return <InterviewPage />;
      case 'projects':
        return <ProjectsPage />;
      case 'analytics':
        return <AnalyticsPage />;
      case 'gamification':
        return <GamificationPage />;
      case 'profile':
        return <ProfilePage />;
      default:
        return <DashboardPage onNavigate={setActivePage} />;
    }
  };

  return (
    <Layout activePage={activePage} onNavigate={setActivePage}>
      <AnimatePresence mode="wait">
        <motion.div
          key={activePage}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -6 }}
          transition={{ duration: 0.2 }}
        >
          {renderPage()}
        </motion.div>
      </AnimatePresence>
    </Layout>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}

