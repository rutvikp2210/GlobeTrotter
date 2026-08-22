/**
 * Pre-populated activities for major Indian cities.
 * Images use Unsplash source URLs (free, no API key needed).
 * 10-15 activities per city covering all types.
 */

export const CITY_ACTIVITIES = {
  // ─── DELHI ──────────────────────────────────────────────────────────────
  Delhi: [
    { name: 'Red Fort', type: 'SIGHTSEEING', cost: 50,  duration: 2, time: '09:00', desc: 'UNESCO World Heritage Site & iconic Mughal fortress.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
    { name: 'Qutub Minar', type: 'SIGHTSEEING', cost: 40, duration: 1.5, time: '10:00', desc: '73-metre minaret, tallest brick minaret in the world.', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'India Gate', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '18:00', desc: 'War memorial and popular evening hangout spot.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Humayun\'s Tomb', type: 'SIGHTSEEING', cost: 40, duration: 1.5, time: '11:00', desc: 'First garden-tomb in the Indian subcontinent.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Lotus Temple', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '10:00', desc: 'Architectural marvel shaped like a blooming lotus.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Chandni Chowk Street Food', type: 'FOOD', cost: 400, duration: 2, time: '12:00', desc: 'Jalebi, chole bhature & parantha in Old Delhi.', img: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80' },
    { name: 'Dilli Haat', type: 'SIGHTSEEING', cost: 30, duration: 2, time: '14:00', desc: 'Open-air craft bazaar with pan-India handlooms.', img: 'https://images.unsplash.com/photo-1582719508461-905c673771fd?w=600&q=80' },
    { name: 'Akshardham Temple', type: 'SIGHTSEEING', cost: 0, duration: 3, time: '10:00', desc: 'Ornate Hindu temple complex with boat ride & show.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Connaught Place Dinner', type: 'FOOD', cost: 1200, duration: 1.5, time: '20:00', desc: 'Fine dining at CP\'s iconic Georgian-style restaurants.', img: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80' },
    { name: 'Delhi Metro Heritage Walk', type: 'ADVENTURE', cost: 200, duration: 3, time: '08:00', desc: 'Guided walk through the walled city of Shahjahanabad.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
    { name: 'Lodi Garden Morning Walk', type: 'RELAXATION', cost: 0, duration: 1, time: '07:00', desc: 'Historic gardens with medieval tombs & peaceful greenery.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Hauz Khas Village', type: 'FOOD', cost: 800, duration: 2.5, time: '19:00', desc: 'Artsy village with cafes, bars & a medieval reservoir.', img: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80' },
    { name: 'National Museum Visit', type: 'SIGHTSEEING', cost: 20, duration: 2, time: '10:00', desc: '5000-year-old artefacts spanning India\'s entire history.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Sarojini Nagar Shopping', type: 'OTHER', cost: 1500, duration: 2, time: '11:00', desc: 'Budget fashion market famous across India.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Sound & Light Show Red Fort', type: 'SIGHTSEEING', cost: 100, duration: 1, time: '19:30', desc: 'Dramatic retelling of India\'s history at the fort.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
  ],

  // ─── MUMBAI ─────────────────────────────────────────────────────────────
  Mumbai: [
    { name: 'Gateway of India', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '09:00', desc: 'Iconic 26-metre arch overlooking the Arabian Sea.', img: 'https://images.unsplash.com/photo-1529253355930-ddbe423a2ac7?w=600&q=80' },
    { name: 'Elephanta Caves', type: 'SIGHTSEEING', cost: 600, duration: 4, time: '09:30', desc: 'UNESCO rock-cut cave temples via ferry from Gateway.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
    { name: 'Marine Drive Sunset', type: 'RELAXATION', cost: 0, duration: 1.5, time: '17:30', desc: 'Queen\'s Necklace — the iconic crescent-shaped promenade.', img: 'https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=600&q=80' },
    { name: 'Juhu Beach', type: 'RELAXATION', cost: 200, duration: 2, time: '17:00', desc: 'Famous beach with pav bhaji, bhel puri & camel rides.', img: 'https://images.unsplash.com/photo-1590080875852-4b25ce4b5a49?w=600&q=80' },
    { name: 'Taj Mahal Palace High Tea', type: 'FOOD', cost: 2500, duration: 1.5, time: '15:00', desc: 'Legendary high tea at one of India\'s finest hotels.', img: 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&q=80' },
    { name: 'Dharavi Slum Tour', type: 'ADVENTURE', cost: 900, duration: 2.5, time: '09:00', desc: 'Eye-opening guided tour through Asia\'s largest slum.', img: 'https://images.unsplash.com/photo-1529253355930-ddbe423a2ac7?w=600&q=80' },
    { name: 'Bollywood Studio Tour', type: 'SIGHTSEEING', cost: 1500, duration: 3, time: '10:00', desc: 'Film City or Filmistan — see Bollywood behind the scenes.', img: 'https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=600&q=80' },
    { name: 'Crawford Market Visit', type: 'OTHER', cost: 500, duration: 1.5, time: '11:00', desc: 'Victorian-era wholesale market for fresh produce & spices.', img: 'https://images.unsplash.com/photo-1542838132-92c53300491e?w=600&q=80' },
    { name: 'Colaba Causeway Shopping', type: 'OTHER', cost: 1000, duration: 2, time: '12:00', desc: 'Street market for handicrafts, jewellery & clothes.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Chhatrapati Shivaji Museum', type: 'SIGHTSEEING', cost: 85, duration: 2, time: '10:30', desc: 'Premier art & history museum in a grand colonial building.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Haji Ali Dargah', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '14:00', desc: 'Indo-Islamic shrine on a tiny islet accessible at low tide.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Versova Fishing Village', type: 'OTHER', cost: 100, duration: 2, time: '07:00', desc: 'Watch fishermen bring in the morning catch & explore the coast.', img: 'https://images.unsplash.com/photo-1590080875852-4b25ce4b5a49?w=600&q=80' },
    { name: 'Bandra Bandstand', type: 'RELAXATION', cost: 0, duration: 1, time: '18:00', desc: 'Seafront promenade with SRK\'s Mannat & beautiful sunset.', img: 'https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=600&q=80' },
    { name: 'Worli Sea Link Night Drive', type: 'SIGHTSEEING', cost: 75, duration: 0.5, time: '21:00', desc: 'Spectacular cable-stayed bridge lit up at night.', img: 'https://images.unsplash.com/photo-1529253355930-ddbe423a2ac7?w=600&q=80' },
  ],

  // ─── BANGALORE ──────────────────────────────────────────────────────────
  Bangalore: [
    { name: 'Lalbagh Botanical Garden', type: 'RELAXATION', cost: 20, duration: 2, time: '08:00', desc: '240-acre garden with a glasshouse & rare plant species.', img: 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80' },
    { name: 'Cubbon Park', type: 'RELAXATION', cost: 0, duration: 1.5, time: '07:00', desc: 'Lung of Bangalore — 300 acres of greenery in the city centre.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Vidhana Soudha', type: 'SIGHTSEEING', cost: 0, duration: 0.5, time: '18:00', desc: 'Magnificent granite seat of the state legislature.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'ISKCON Bangalore Temple', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '10:00', desc: 'One of the largest ISKCON temples in the world.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'UB City Rooftop Dining', type: 'FOOD', cost: 2000, duration: 2, time: '19:30', desc: 'Bangalore\'s most upscale mall with fine dining.', img: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80' },
    { name: 'Commercial Street Shopping', type: 'OTHER', cost: 1500, duration: 2, time: '11:00', desc: 'Best street for clothes, jewellery & knick-knacks.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Nandi Hills Sunrise Trek', type: 'ADVENTURE', cost: 50, duration: 5, time: '05:00', desc: '60 km drive to catch Bangalore\'s best sunrise view.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
    { name: 'Bangalore Palace', type: 'SIGHTSEEING', cost: 230, duration: 1.5, time: '10:00', desc: 'Tudor-style palace with wood carvings & fortified towers.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Tippu Sultan\'s Summer Palace', type: 'SIGHTSEEING', cost: 15, duration: 1, time: '11:00', desc: 'Ornate teak-wood palace from the 18th century.', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'Koramangala Cafe Hopping', type: 'FOOD', cost: 600, duration: 2, time: '10:00', desc: 'Bangalore\'s cafe capital — artisanal coffee & brunch.', img: 'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=600&q=80' },
    { name: 'Bannerghatta National Park', type: 'ADVENTURE', cost: 800, duration: 4, time: '09:00', desc: 'Safari to see tigers, lions, bears & elephants up close.', img: 'https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=600&q=80' },
    { name: 'Indiranagar Bar Crawl', type: 'FOOD', cost: 1500, duration: 3, time: '20:00', desc: 'Bangalore\'s nightlife hub with India\'s best craft beer.', img: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80' },
    { name: 'HAL Aerospace Museum', type: 'SIGHTSEEING', cost: 50, duration: 2, time: '10:00', desc: 'Aircraft exhibits including Marut & HJT-16 Kiran jets.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
  ],

  // ─── CHENNAI ─────────────────────────────────────────────────────────────
  Chennai: [
    { name: 'Marina Beach', type: 'RELAXATION', cost: 0, duration: 2, time: '07:00', desc: 'World\'s 2nd longest urban beach — 13 km of golden sands.', img: 'https://images.unsplash.com/photo-1590080875852-4b25ce4b5a49?w=600&q=80' },
    { name: 'Kapaleeshwarar Temple', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '09:00', desc: 'Dravidian-style Shiva temple with 37-metre gopuram.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Mahabalipuram Day Trip', type: 'SIGHTSEEING', cost: 500, duration: 6, time: '08:00', desc: 'UNESCO World Heritage shore temples, 60 km south.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Government Museum', type: 'SIGHTSEEING', cost: 15, duration: 2, time: '10:00', desc: 'Second oldest museum in India — brilliant Chola bronzes.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Chettinad Cuisine Lunch', type: 'FOOD', cost: 700, duration: 1.5, time: '13:00', desc: 'Fiery and aromatic Chettinad curries at local restaurants.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Birla Planetarium', type: 'SIGHTSEEING', cost: 100, duration: 1.5, time: '11:00', desc: 'Sky shows and astronomical exhibits for all ages.', img: 'https://images.unsplash.com/photo-1479767574301-0fe22f68f28e?w=600&q=80' },
    { name: 'T. Nagar Shopping', type: 'OTHER', cost: 2000, duration: 3, time: '11:00', desc: 'India\'s most profitable retail area — silk sarees & gold.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'San Thome Cathedral', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '09:00', desc: 'Neo-Gothic church built over the tomb of St. Thomas.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Idli at Saravana Bhavan', type: 'FOOD', cost: 200, duration: 1, time: '08:00', desc: 'Iconic South Indian breakfast — idli, vada & filter coffee.', img: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80' },
    { name: 'Anna Salai Craft Walk', type: 'RELAXATION', cost: 0, duration: 2, time: '16:00', desc: 'Explore the heritage buildings along Chennai\'s main road.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Muttukadu Boating', type: 'ADVENTURE', cost: 300, duration: 2, time: '10:00', desc: 'Kayaking and motor boats on a coastal backwater.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Dakshinachitra Heritage Village', type: 'SIGHTSEEING', cost: 300, duration: 3, time: '10:00', desc: 'Living museum showcasing homes from South India.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'ECR Beach Drive', type: 'RELAXATION', cost: 100, duration: 2, time: '17:00', desc: 'Scenic coastal highway with seafood shacks & resorts.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
  ],

  // ─── KOLKATA ─────────────────────────────────────────────────────────────
  Kolkata: [
    { name: 'Victoria Memorial', type: 'SIGHTSEEING', cost: 30, duration: 2, time: '10:00', desc: 'Marble monument to Queen Victoria with excellent museum.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Howrah Bridge', type: 'SIGHTSEEING', cost: 0, duration: 0.5, time: '08:00', desc: 'Iconic cantilever bridge — busiest in India.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Dakshineswar Kali Temple', type: 'SIGHTSEEING', cost: 0, duration: 2, time: '08:00', desc: 'Sacred Kali temple on the Hooghly associated with Ramakrishna.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Park Street Dining', type: 'FOOD', cost: 1000, duration: 2, time: '20:00', desc: 'Kolkata\'s most celebrated restaurant strip.', img: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80' },
    { name: 'Kumartuli Potters District', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '10:00', desc: 'Watch artisans craft clay idols for Durga Puja.', img: 'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=600&q=80' },
    { name: 'Indian Museum', type: 'SIGHTSEEING', cost: 20, duration: 2.5, time: '10:00', desc: 'Largest and oldest museum in India — founded in 1814.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Sundarbans Day Tour', type: 'ADVENTURE', cost: 2500, duration: 10, time: '06:00', desc: 'Mangrove forest boat safari — home to the Royal Bengal Tiger.', img: 'https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=600&q=80' },
    { name: 'Kati Roll & Mishti Doi', type: 'FOOD', cost: 300, duration: 1, time: '12:00', desc: 'Kolkata\'s famous kati roll & sweet mishti doi dessert.', img: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80' },
    { name: 'Tram Heritage Ride', type: 'OTHER', cost: 20, duration: 1, time: '09:00', desc: 'Asia\'s oldest electric tram still running in Kolkata.', img: 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80' },
    { name: 'Eden Gardens Cricket Stadium', type: 'SIGHTSEEING', cost: 100, duration: 1.5, time: '14:00', desc: 'India\'s most historic cricket ground — seats 66,000.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'New Market Shopping', type: 'OTHER', cost: 1500, duration: 2, time: '11:00', desc: 'Sprawling colonial-era covered market since 1874.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Belur Math', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '09:00', desc: 'Headquarters of Ramakrishna Math — architectural wonder.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
  ],

  // ─── GOA ────────────────────────────────────────────────────────────────
  Goa: [
    { name: 'Calangute Beach', type: 'RELAXATION', cost: 200, duration: 3, time: '10:00', desc: 'Queen of Beaches — vibrant sands with water sports.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Baga Beach Nightlife', type: 'FOOD', cost: 1500, duration: 3, time: '21:00', desc: 'Beach clubs, live music and Goan feni cocktails.', img: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80' },
    { name: 'Dudhsagar Waterfalls', type: 'ADVENTURE', cost: 800, duration: 6, time: '08:00', desc: 'Dramatic 310-metre tiered waterfall in the jungle.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Old Goa Churches', type: 'SIGHTSEEING', cost: 0, duration: 2, time: '09:00', desc: 'Basilica of Bom Jesus & Se Cathedral — UNESCO heritage.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Scuba Diving at Grand Island', type: 'ADVENTURE', cost: 2500, duration: 4, time: '08:00', desc: 'Coral reefs, sea turtles & stunning visibility.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Anjuna Flea Market', type: 'OTHER', cost: 1000, duration: 2.5, time: '10:00', desc: 'Iconic Wednesday market for jewellery, clothes & art.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Sunset Cruise', type: 'RELAXATION', cost: 600, duration: 1.5, time: '17:30', desc: 'Mandovi River cruise with live music & dolphins.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Seafood at Fisherman\'s Wharf', type: 'FOOD', cost: 1200, duration: 1.5, time: '13:00', desc: 'Fresh lobster, prawns & Goan fish curry by the sea.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Fort Aguada', type: 'SIGHTSEEING', cost: 30, duration: 1.5, time: '10:00', desc: 'Portuguese 17th-century fort with stunning sea views.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Palolem Beach Kayaking', type: 'ADVENTURE', cost: 500, duration: 2, time: '09:00', desc: 'Sea kayaking around the crescent-shaped Palolem bay.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Spice Plantation Tour', type: 'SIGHTSEEING', cost: 700, duration: 3, time: '10:00', desc: 'Walk through spice farms, elephant ride & Goan lunch.', img: 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80' },
    { name: 'Panjim Heritage Walk', type: 'SIGHTSEEING', cost: 0, duration: 2, time: '09:00', desc: 'Fontainhas — Goa\'s Latin Quarter with colourful houses.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Parasailing at Calangute', type: 'ADVENTURE', cost: 1200, duration: 0.5, time: '10:00', desc: 'Fly 150 feet above the Arabian Sea on a parachute.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
  ],

  // ─── JAIPUR ─────────────────────────────────────────────────────────────
  Jaipur: [
    { name: 'Amber Fort', type: 'SIGHTSEEING', cost: 200, duration: 3, time: '09:00', desc: 'Majestic hillside fort with elephant rides & Sheesh Mahal.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
    { name: 'City Palace', type: 'SIGHTSEEING', cost: 200, duration: 2, time: '10:00', desc: 'Royal complex with museums, courtyards & Mubarak Mahal.', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'Hawa Mahal', type: 'SIGHTSEEING', cost: 50, duration: 1, time: '09:00', desc: 'Palace of Winds — 953 small windows in a honeycombed facade.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Jantar Mantar', type: 'SIGHTSEEING', cost: 200, duration: 1.5, time: '11:00', desc: 'UNESCO astronomical instruments from the 18th century.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Nahargarh Fort Sunset', type: 'SIGHTSEEING', cost: 200, duration: 2, time: '16:00', desc: 'Dramatic hillside fort overlooking the Pink City.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Johari Bazaar Gems', type: 'OTHER', cost: 2000, duration: 2, time: '11:00', desc: 'Jaipur is India\'s gem capital — shop for precious stones.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Chokhi Dhani Dinner', type: 'FOOD', cost: 900, duration: 3, time: '18:00', desc: 'Rajasthani village resort with folk dances & traditional food.', img: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80' },
    { name: 'Hot Air Balloon Ride', type: 'ADVENTURE', cost: 8000, duration: 1.5, time: '06:00', desc: 'Float over forts & deserts at sunrise — unforgettable.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
    { name: 'Galta Ji Monkey Temple', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '08:00', desc: 'Temple complex filled with hundreds of langur monkeys.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Block Printing Workshop', type: 'OTHER', cost: 500, duration: 2, time: '10:00', desc: 'Learn traditional Jaipur hand block printing on fabric.', img: 'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=600&q=80' },
    { name: 'Panna Meena ka Kund', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '09:00', desc: 'Stunning 16th-century step well with geometric staircases.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Lassi at Lassiwala', type: 'FOOD', cost: 100, duration: 0.5, time: '11:00', desc: 'Legendary clay-pot lassi — a Jaipur institution since 1944.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Rambagh Palace Tour', type: 'RELAXATION', cost: 1500, duration: 2, time: '15:00', desc: 'Afternoon tea in the former royal palace gardens.', img: 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&q=80' },
  ],

  // ─── HYDERABAD ───────────────────────────────────────────────────────────
  Hyderabad: [
    { name: 'Charminar', type: 'SIGHTSEEING', cost: 25, duration: 1.5, time: '09:00', desc: 'Iconic 400-year-old monument at the heart of the old city.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Golconda Fort', type: 'SIGHTSEEING', cost: 15, duration: 3, time: '09:00', desc: 'Medieval fort famous for acoustic effects & Kohinoor diamond.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Hyderabadi Biryani at Paradise', type: 'FOOD', cost: 600, duration: 1, time: '13:00', desc: 'The most famous Dum Biryani restaurant in the world.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Hussain Sagar Lake Cruise', type: 'RELAXATION', cost: 300, duration: 1.5, time: '17:00', desc: 'Boat to the giant Buddha statue on a lake island.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Salar Jung Museum', type: 'SIGHTSEEING', cost: 20, duration: 3, time: '10:00', desc: 'One-man collection museum with 43,000 world art objects.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Ramoji Film City', type: 'ADVENTURE', cost: 1150, duration: 7, time: '09:00', desc: 'World\'s largest film studio complex & theme park.', img: 'https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=600&q=80' },
    { name: 'Chowmahalla Palace', type: 'SIGHTSEEING', cost: 80, duration: 1.5, time: '10:00', desc: 'Nizams\' royal palace complex with vintage cars.', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'Laad Bazaar Bangles', type: 'OTHER', cost: 500, duration: 1.5, time: '11:00', desc: 'Famous bangle market right next to Charminar.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Sound & Light Show Golconda', type: 'SIGHTSEEING', cost: 130, duration: 1, time: '19:00', desc: 'Dramatic history of the fort narrated by Amitabh Bachchan.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Irani Chai at Nimrah Cafe', type: 'FOOD', cost: 50, duration: 1, time: '08:00', desc: 'Hyderabad\'s signature Irani chai & Osmania biscuits.', img: 'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=600&q=80' },
    { name: 'Birla Mandir', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '08:00', desc: 'White marble temple atop Naubat Pahad hill with city views.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Nehru Zoological Park', type: 'ADVENTURE', cost: 80, duration: 3, time: '09:00', desc: 'One of India\'s largest zoos with white tigers & lions.', img: 'https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=600&q=80' },
    { name: 'Cyber City Rooftop Bar', type: 'FOOD', cost: 1500, duration: 2, time: '20:00', desc: 'HITEC City skyline views with cocktails & Hyderabadi fusion.', img: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80' },
  ],

  // ─── GOA NORTH (Panaji) ───────────────────────────────────────────────────
  Panaji: [
    { name: 'Fontainhas Heritage Walk', type: 'SIGHTSEEING', cost: 0, duration: 2, time: '09:00', desc: 'Latin Quarter with Portuguese-era colourful houses.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Mandovi River Cruise', type: 'RELAXATION', cost: 600, duration: 1.5, time: '18:00', desc: 'Sunset cruise with live folk music and Goan feni.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Casino Pride Night', type: 'OTHER', cost: 2000, duration: 4, time: '21:00', desc: 'India\'s famous floating casino on the Mandovi River.', img: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80' },
  ],

  // ─── AGRA ────────────────────────────────────────────────────────────────
  Agra: [
    { name: 'Taj Mahal Sunrise', type: 'SIGHTSEEING', cost: 1100, duration: 3, time: '06:00', desc: 'The world\'s greatest monument to love at golden hour.', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'Agra Fort', type: 'SIGHTSEEING', cost: 650, duration: 2, time: '10:00', desc: 'Mighty red sandstone fort where Shah Jahan was imprisoned.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
    { name: 'Fatehpur Sikri', type: 'SIGHTSEEING', cost: 610, duration: 3, time: '08:00', desc: 'Akbar\'s UNESCO-listed abandoned royal city, 40 km away.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Mehtab Bagh Sunset', type: 'RELAXATION', cost: 300, duration: 1, time: '17:00', desc: 'Garden directly across the Yamuna from the Taj Mahal.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Petha & Mughal Sweets', type: 'FOOD', cost: 200, duration: 1, time: '11:00', desc: 'Agra\'s famous petha candy & Mughlai cuisine.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Kinari Bazaar Shopping', type: 'OTHER', cost: 1000, duration: 1.5, time: '12:00', desc: 'Marble inlay souvenirs, jewellery & Mughal crafts.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Taj Mahal by Moonlight', type: 'SIGHTSEEING', cost: 750, duration: 1.5, time: '20:30', desc: 'Special full-moon viewing of the Taj (selected nights).', img: 'https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80' },
    { name: 'Boat Ride on Yamuna', type: 'RELAXATION', cost: 400, duration: 1, time: '06:30', desc: 'Early morning row boat with views of Taj & Agra Fort.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Itmad-ud-Daulah\'s Tomb', type: 'SIGHTSEEING', cost: 310, duration: 1.5, time: '11:00', desc: 'Baby Taj — first Mughal structure built in white marble.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Dayal Bagh Temple', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '09:00', desc: 'Under-construction marble temple to rival the Taj Mahal.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Mughal-era Hamam Bath', type: 'RELAXATION', cost: 1200, duration: 2, time: '14:00', desc: 'Traditional steam bath at a heritage spa in Agra.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
  ],

  // ─── VARANASI ────────────────────────────────────────────────────────────
  Varanasi: [
    { name: 'Ganga Aarti at Dashashwamedh Ghat', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '18:30', desc: 'Spectacular evening fire ritual by priests on the Ganga.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Sunrise Boat Ride', type: 'RELAXATION', cost: 400, duration: 2, time: '05:30', desc: 'Float past 84 ghats as the holy city wakes up.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Kashi Vishwanath Temple', type: 'SIGHTSEEING', cost: 0, duration: 2, time: '08:00', desc: 'Holiest Shiva temple — rebuilt in gold by Maratha rulers.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Old City Chai Walk', type: 'FOOD', cost: 200, duration: 2, time: '10:00', desc: 'Navigate the labyrinthine lanes sampling chai & kachori.', img: 'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=600&q=80' },
    { name: 'Sarnath Buddhist Site', type: 'SIGHTSEEING', cost: 200, duration: 3, time: '09:00', desc: 'Where Buddha gave his first sermon — 10 km from Varanasi.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Silk Weaving Workshop', type: 'OTHER', cost: 0, duration: 2, time: '11:00', desc: 'See Banarasi silk being woven on traditional handlooms.', img: 'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=600&q=80' },
    { name: 'Manikarnika Ghat', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '07:00', desc: 'The sacred cremation ghat — burning round the clock.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Thandai & Bhang Lassi', type: 'FOOD', cost: 150, duration: 0.5, time: '13:00', desc: 'Varanasi\'s famous thandai — a spiced milk drink.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Boat Cremation Ceremony Witness', type: 'OTHER', cost: 0, duration: 1.5, time: '19:00', desc: 'Observe the ancient Hindu last rites from a respectful distance.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Ramnagar Fort', type: 'SIGHTSEEING', cost: 15, duration: 2, time: '10:00', desc: '18th-century fort across the river with vintage car museum.', img: 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80' },
  ],

  // ─── MANALI ──────────────────────────────────────────────────────────────
  Manali: [
    { name: 'Rohtang Pass', type: 'ADVENTURE', cost: 1500, duration: 6, time: '06:00', desc: '13,000 ft mountain pass with snow & panoramic Himalayas.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
    { name: 'Solang Valley Snow Activities', type: 'ADVENTURE', cost: 1000, duration: 4, time: '09:00', desc: 'Skiing, zorbing & paragliding in a snow-filled valley.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Hadimba Devi Temple', type: 'SIGHTSEEING', cost: 0, duration: 1.5, time: '10:00', desc: '1553 CE pagoda temple in a cedar forest.', img: 'https://images.unsplash.com/photo-1630369168267-f5af58b61bba?w=600&q=80' },
    { name: 'Old Manali Cafes', type: 'FOOD', cost: 600, duration: 2, time: '11:00', desc: 'Bohemian cafes serving apple pie, Nutella crepes & momos.', img: 'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=600&q=80' },
    { name: 'Beas River Rafting', type: 'ADVENTURE', cost: 600, duration: 2, time: '09:00', desc: 'Grade 2-3 rapids on the mighty Beas River.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Naggar Castle', type: 'SIGHTSEEING', cost: 100, duration: 2, time: '10:00', desc: 'Ancient castle with Roerich Art Gallery, 20 km away.', img: 'https://images.unsplash.com/photo-1562979314-bee7453e911c?w=600&q=80' },
    { name: 'Jogini Waterfall Trek', type: 'ADVENTURE', cost: 0, duration: 3, time: '08:00', desc: 'Easy 2-hour trek to a 160-ft waterfall near Vashisht.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
    { name: 'Vashisht Hot Springs', type: 'RELAXATION', cost: 50, duration: 1.5, time: '15:00', desc: 'Sulphur hot springs inside an ancient Shiva temple.', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Manali Mall Road Evening', type: 'OTHER', cost: 500, duration: 2, time: '17:00', desc: 'Shopping for woolens, apple jam & local handicrafts.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Campfire Dinner by Beas', type: 'RELAXATION', cost: 800, duration: 3, time: '19:00', desc: 'BBQ by the river with stargazing in clear Himalayan skies.', img: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80' },
    { name: 'Paragliding at Dobhi', type: 'ADVENTURE', cost: 2500, duration: 1, time: '10:00', desc: 'Tandem paragliding over the Kullu Valley.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
  ],

  // ─── KOCHI ───────────────────────────────────────────────────────────────
  Kochi: [
    { name: 'Chinese Fishing Nets Sunrise', type: 'SIGHTSEEING', cost: 100, duration: 1.5, time: '06:00', desc: 'Iconic 600-year-old cantilever fishing nets at Fort Kochi.', img: 'https://images.unsplash.com/photo-1590080875852-4b25ce4b5a49?w=600&q=80' },
    { name: 'Fort Kochi Heritage Walk', type: 'SIGHTSEEING', cost: 0, duration: 2.5, time: '09:00', desc: 'Colonial streets, synagogue, Dutch palace & spice markets.', img: 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80' },
    { name: 'Kerala Backwater Houseboat', type: 'RELAXATION', cost: 6000, duration: 24, time: '11:00', desc: 'Overnight kettuvallam cruise through Alleppey backwaters.', img: 'https://images.unsplash.com/photo-1559827291-72ee739d0d9a?w=600&q=80' },
    { name: 'Kathakali Performance', type: 'SIGHTSEEING', cost: 350, duration: 2, time: '18:00', desc: 'Classical Kerala dance-drama with elaborate makeup.', img: 'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=600&q=80' },
    { name: 'Kerala Fish Curry Lunch', type: 'FOOD', cost: 500, duration: 1.5, time: '13:00', desc: 'Banana-leaf meal with karimeen pollichathu & appam.', img: 'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=600&q=80' },
    { name: 'Munnar Tea Estate Drive', type: 'ADVENTURE', cost: 1200, duration: 8, time: '07:00', desc: '130 km drive to rolling green tea gardens at 6000 ft.', img: 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80' },
    { name: 'Paradesi Synagogue', type: 'SIGHTSEEING', cost: 0, duration: 1, time: '10:00', desc: 'Oldest active synagogue in the Commonwealth (1568).', img: 'https://images.unsplash.com/photo-1598977764855-7f0e37ce7600?w=600&q=80' },
    { name: 'Ayurvedic Massage', type: 'RELAXATION', cost: 2000, duration: 1.5, time: '10:00', desc: 'Traditional Kerala Abhyangam full-body oil massage.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
    { name: 'Cherai Beach Day Trip', type: 'RELAXATION', cost: 300, duration: 5, time: '09:00', desc: 'Serene backwater-meets-sea beach, 25 km from Kochi.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Spice Market Tour', type: 'OTHER', cost: 0, duration: 1.5, time: '11:00', desc: 'Matancherry\'s spice warehouses — pepper, cardamom & nutmeg.', img: 'https://images.unsplash.com/photo-1542838132-92c53300491e?w=600&q=80' },
  ],

  // ─── CHANDIGARH ──────────────────────────────────────────────────────────
  Chandigarh: [
    { name: 'Rock Garden', type: 'SIGHTSEEING', cost: 30, duration: 2, time: '09:00', desc: '40-acre sculpture garden made from industrial waste.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Sukhna Lake', type: 'RELAXATION', cost: 50, duration: 2, time: '07:00', desc: 'Man-made lake at the Shivalik foothills — boating & walks.', img: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80' },
    { name: 'Rose Garden', type: 'RELAXATION', cost: 30, duration: 1.5, time: '09:00', desc: 'Asia\'s largest rose garden with 1600 rose species.', img: 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80' },
    { name: 'Capitol Complex', type: 'SIGHTSEEING', cost: 300, duration: 2, time: '10:00', desc: 'UNESCO Le Corbusier masterpiece — the legislative complex.', img: 'https://images.unsplash.com/photo-1596422846543-75c6fc197f11?w=600&q=80' },
    { name: 'Sector 17 Shopping', type: 'OTHER', cost: 1500, duration: 2, time: '11:00', desc: 'Chandigarh\'s planned commercial hub with great shopping.', img: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&q=80' },
    { name: 'Butter Chicken at Pal Dhaba', type: 'FOOD', cost: 600, duration: 1.5, time: '20:00', desc: 'Punjab\'s legendary roadside dhaba for authentic Punjabi food.', img: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600&q=80' },
    { name: 'Kasauli Hill Station', type: 'ADVENTURE', cost: 500, duration: 6, time: '08:00', desc: 'Charming colonial hill station 65 km from Chandigarh.', img: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80' },
    { name: 'Government Museum', type: 'SIGHTSEEING', cost: 10, duration: 1.5, time: '10:00', desc: 'Remarkable Gandhara sculpture collection.', img: 'https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?w=600&q=80' },
  ],
}

/**
 * Returns activities for a city (case-insensitive, partial match).
 * Falls back to a generic set if city not found.
 */
export function getActivitiesForCity(city) {
  if (!city) return []
  const key = Object.keys(CITY_ACTIVITIES).find(
    k => k.toLowerCase() === city.toLowerCase() ||
         city.toLowerCase().includes(k.toLowerCase())
  )
  return key ? CITY_ACTIVITIES[key] : []
}
