// Development dataset for UI development only
// This is sample data for building the frontend structure
// The final project will use hybrid dataset: public reference + documented artisan knowledge

export const crafts = [
  {
    id: 'pottery-wheel',
    name: 'Pottery on the Wheel',
    region: 'Various Regions',
    category: 'Pottery',
    status: 'Sample Data',
    description: 'Traditional pottery techniques using the potter\'s wheel to create functional and decorative vessels.',
    image: 'https://images.unsplash.com/photo-1565193566173-7a0ee3dbe261?w=800&q=80',
    introduction: 'Pottery on the wheel is an ancient craft that requires skill, patience, and understanding of clay properties. This craft has been passed down through generations.',
    about: 'Wheel-thrown pottery combines technical skill with artistic expression. The potter must understand clay consistency, wheel speed, and hand pressure to create balanced, symmetrical pieces.',
    materials: [
      'Clay (earthenware, stoneware, or porcelain)',
      'Water',
      'Glaze materials',
      'Tools for shaping and trimming'
    ],
    tools: [
      'Potter\'s wheel',
      'Wire cutting tool',
      'Sponges',
      'Trimming tools',
      'Kiln for firing'
    ]
  },
  {
    id: 'basket-weaving',
    name: 'Traditional Basket Weaving',
    region: 'Various Regions',
    category: 'Weaving',
    status: 'Sample Data',
    description: 'Creating functional baskets using traditional weaving techniques with natural materials.',
    image: 'https://images.unsplash.com/photo-1611564269777-aed92be5c2b5?w=800&q=80',
    introduction: 'Basket weaving is one of the oldest crafts, combining functionality with artistic design using locally sourced natural materials.',
    about: 'Traditional basket weaving requires understanding of material properties, structural integrity, and regional design patterns. Each basket tells a story.',
    materials: [
      'Natural fibers (willow, reed, bamboo)',
      'Binding materials',
      'Natural dyes (optional)'
    ],
    tools: [
      'Cutting tools',
      'Awl',
      'Measuring tape',
      'Soaking container'
    ]
  },
  {
    id: 'wood-carving',
    name: 'Traditional Wood Carving',
    region: 'Various Regions',
    category: 'Woodwork',
    status: 'Sample Data',
    description: 'Hand-carving wood to create decorative and functional objects using traditional techniques.',
    image: 'https://images.unsplash.com/photo-1452860606245-08befc0ff44b?w=800&q=80',
    introduction: 'Wood carving is a traditional craft that transforms raw wood into art and functional objects through skilled use of carving tools.',
    about: 'Traditional wood carving requires knowledge of wood grain, tool angles, and design principles passed through generations of craftspeople.',
    materials: [
      'Seasoned wood (various types)',
      'Finishing oils',
      'Sandpaper'
    ],
    tools: [
      'Carving knives',
      'Chisels',
      'Gouges',
      'Mallet',
      'Sharpening stones'
    ]
  },
  {
    id: 'textile-dyeing',
    name: 'Natural Textile Dyeing',
    region: 'Various Regions',
    category: 'Textiles',
    status: 'Sample Data',
    description: 'Dyeing fabrics using natural plant-based dyes and traditional techniques.',
    image: 'https://images.unsplash.com/photo-1610992015732-2449b76344bc?w=800&q=80',
    introduction: 'Natural dyeing uses plants, minerals, and traditional knowledge to create beautiful, lasting colors on textiles.',
    about: 'Traditional natural dyeing is a complex craft requiring understanding of mordants, dye extraction, and color fastness.',
    materials: [
      'Natural fibers (cotton, wool, silk)',
      'Plant materials for dye',
      'Mordants',
      'Water'
    ],
    tools: [
      'Dye pots',
      'Stirring tools',
      'Strainers',
      'Measuring cups',
      'Heat source'
    ]
  }
];

export function getCraftById(id) {
  return crafts.find(craft => craft.id === id);
}

export function getAllCrafts() {
  return crafts;
}
