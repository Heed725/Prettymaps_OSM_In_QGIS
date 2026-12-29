"""Style definitions. Edit this file to change colours, widths or tags.

Tags are written as {key: [values]}; a feature matches when ANY of them match.
The download tool builds its Overpass query from these same tags.
"""

_EDGE = '#2F3737'

GREEN = {'landuse': ['grass', 'meadow', 'recreation_ground'],
         'leisure': ['park', 'garden'],
         'natural': ['island', 'wood', 'grassland']}
FOREST = {'landuse': ['forest'], 'natural': ['tree_row', 'scrub']}
WATER = {'natural': ['water', 'bay'],
         'waterway': ['river', 'stream', 'canal', 'drain'],
         'landuse': ['reservoir', 'basin']}
BEACH = {'natural': ['beach', 'sand'], 'leisure': ['beach_resort']}
FARMLAND = {'landuse': ['farmland', 'farmyard', 'orchard', 'vineyard', 'allotments']}
PARKING = {'amenity': ['parking'], 'highway': ['pedestrian', 'footway'],
           'man_made': ['pier'], 'leisure': ['plaza'], 'place': ['square']}


def _area(label, tags, fill, edge=_EDGE, edge_width=0.3, opacity=1.0):
    return {'label': label, 'tags': tags, 'fill': fill, 'edge': edge,
            'edge_width': edge_width, 'opacity': opacity}


def _road(label, values, width, color=_EDGE):
    return {'label': label, 'values': values, 'width': width, 'color': color}


_PRETTY_ROADS = [
    _road('Motorway', ['motorway', 'motorway_link'], 1.2),
    _road('Trunk', ['trunk', 'trunk_link'], 1.1),
    _road('Primary', ['primary', 'primary_link'], 1.0),
    _road('Secondary', ['secondary', 'secondary_link'], 0.9),
    _road('Tertiary', ['tertiary', 'tertiary_link'], 0.8),
    _road('Residential', ['residential'], 0.6),
    _road('Unclassified', ['unclassified'], 0.5),
    _road('Living street', ['living_street'], 0.5),
    _road('Service', ['service'], 0.4),
    _road('Pedestrian', ['pedestrian'], 0.4),
    _road('Footway / path', ['footway', 'path'], 0.3),
    _road('Cycleway', ['cycleway'], 0.3),
    _road('Track', ['track'], 0.3),
    _road('Other', None, 0.3),  # None = every highway not listed above
]

_PRETTY_BUILDINGS = {'fills': ['#FFC857', '#E9724C', '#C5283D'],
                     'edge': _EDGE, 'edge_width': 0.15, 'opacity': 1.0}

STYLES = [
    {
        'name': 'Prettymaps',
        'background': '#F2F4CB',
        'areas': [
            _area('Green spaces', GREEN, '#D0F1BF'),
            _area('Forest', FOREST, '#64B96A'),
            _area('Water', WATER, '#a1e3ff'),
            _area('Parking / pedestrian', PARKING, '#F2F4CB'),
        ],
        'buildings': _PRETTY_BUILDINGS,
        'roads': _PRETTY_ROADS,
        'railway': None,
    },
    {
        'name': 'Prettymaps 2 (adds beaches and farmland)',
        'background': '#F2F4CB',
        'areas': [
            _area('Green spaces', GREEN, '#D0F1BF'),
            _area('Forest', FOREST, '#64B96A'),
            _area('Water', WATER, '#a1e3ff'),
            _area('Beaches', BEACH, '#fdeab7'),
            _area('Farmland', FARMLAND, '#ffaf00'),
            _area('Parking / pedestrian', PARKING, '#F2F4CB'),
        ],
        'buildings': _PRETTY_BUILDINGS,
        'roads': _PRETTY_ROADS,
        'railway': None,
    },
    {
        'name': 'Green-Grey (with railways)',
        'background': '#FFFFFF',
        'areas': [
            _area('Grass', {'landuse': ['grass', 'meadow'], 'natural': ['grassland']},
                  '#DCE498', '#DCE498', 0.2, 0.7),
            _area('Park', {'leisure': ['park', 'garden', 'playground'],
                           'landuse': ['recreation_ground']},
                  '#DAE0A0', '#DAE0A0', 0.2, 0.7),
            _area('Forest', {'landuse': ['forest'],
                             'natural': ['wood', 'tree_row', 'scrub']},
                  '#A4AB63', '#A4AB63', 0.2, 0.7),
            _area('Water', WATER, '#8AC6D5', '#8AC6D5', 0.3, 0.7),
        ],
        'buildings': {'fills': ['#A4A4A2'], 'edge': '#A4A4A2',
                      'edge_width': 0.2, 'opacity': 0.8},
        'roads': [
            _road('Motorway', ['motorway', 'motorway_link'], 1.0, '#000000'),
            _road('Trunk', ['trunk', 'trunk_link'], 0.9, '#000000'),
            _road('Primary', ['primary', 'primary_link'], 0.8, '#1a1a1a'),
            _road('Secondary', ['secondary', 'secondary_link'], 0.7, '#333333'),
            _road('Tertiary', ['tertiary', 'tertiary_link'], 0.6, '#4d4d4d'),
            _road('Residential', ['residential'], 0.5, '#666666'),
            _road('Unclassified', ['unclassified'], 0.45, '#808080'),
            _road('Service', ['service'], 0.4, '#808080'),
            _road('Living street', ['living_street'], 0.4, '#666666'),
            _road('Pedestrian', ['pedestrian'], 0.35, '#999999'),
            _road('Footway', ['footway'], 0.3, '#999999'),
            _road('Path', ['path'], 0.3, '#b3b3b3'),
            _road('Cycleway', ['cycleway'], 0.3, '#b3b3b3'),
            _road('Track', ['track'], 0.25, '#b3b3b3'),
        ],
        'railway': {'color': '#FF8C00', 'width': 1.0},
    },
]

STYLE_NAMES = [s['name'] for s in STYLES]
