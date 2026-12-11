import { getCraftImage } from '../data/craftImages.js';
const craftImage = (id) => getCraftImage(id, import.meta.env.BASE_URL);
const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');
function formatCraft(craft) {
  return {...craft, id: craft.craft_id, name: craft.craft_name || craft.name,
    region: [craft.location?.district || craft.district, craft.location?.state || craft.state].filter(Boolean).join(', ') || craft.region || 'Tamil Nadu',
    status: craft.research_status === 'introductory' ? 'Introductory research' : 'Available', ...craftImage(craft.craft_id)};
}
async function get(path) {
  const response = await fetch(`${API_BASE_URL}${path}`, {signal: AbortSignal.timeout(12000)});
  if (!response.ok) throw new Error(`API error: ${response.status}`);
  return response.json();
}
export async function getAllCrafts() { return (await get('/api/crafts')).map(formatCraft); }
export async function getCraftById(id) { return formatCraft(await get(`/api/crafts/${encodeURIComponent(id)}`)); }
export async function getCraftLessons(id) {
  return (await get(`/api/crafts/${encodeURIComponent(id)}/lessons`)).map(l => ({...l, keyPoints: l.key_points || [], commonMistake: l.common_mistake, expertTip: l.expert_tip, ...craftImage(id)}));
}
