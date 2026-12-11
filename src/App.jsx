import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import Home from './pages/Home';
import Crafts from './pages/Crafts';
import CraftDetail from './pages/CraftDetail';
import Lesson from './pages/Lesson';
import AskArtisan from './pages/AskArtisan';
import Learning from './pages/Learning';
import About from './pages/About';
import './App.css';

function App() {
  return (
    <Router>
      <MainLayout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/crafts" element={<Crafts />} />
          <Route path="/crafts/:craftId" element={<CraftDetail />} />
          <Route path="/learn/:craftId/:lessonId" element={<Lesson />} />
          <Route path="/ask" element={<AskArtisan />} />
          <Route path="/learning" element={<Learning />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </MainLayout>
    </Router>
  );
}

export default App;
