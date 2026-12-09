from copy import deepcopy
from pathlib import Path
from math import atan2, ceil, cos, hypot, pi, sin, tan
import csv
import xml.etree.ElementTree as ET


WORLD = Path(__file__).resolve().parent
TRACKS = {
    'oval': ([(-1.45, 0), (1.45, 0), (1.45, 1.55), (-1.45, 1.55)], [.75] * 4),
    'segitiga': ([(-1.55, 0), (1.55, 0), (-.27, 2.2)], [.52, .55, .62]),
    'chicane': ([(-2.3, 0), (.7, 0), (1.6, .75), (2.8, .75), (2.8, 2.5), (-2.3, 2.5)],
                 [.60, .68, .54, .55, .68, .64]),
}
WIDTH = .050
STEP = .035


def path(points, radii):
    """Join tangent circular arcs and straight segments in travel order."""
    arcs = []
    for i, (x, y) in enumerate(points):
        px, py = points[i - 1]
        nx, ny = points[(i + 1) % len(points)]
        phi = atan2(y - py, x - px)
        next_phi = atan2(ny - y, nx - x)
        change = atan2(sin(next_phi - phi), cos(next_phi - phi))
        radius = radii[i]
        sign = 1 if change > 0 else -1
        tangent = radius * abs(tan(change / 2))
        start_x, start_y = x - tangent * cos(phi), y - tangent * sin(phi)
        center = (start_x - sign * radius * sin(phi), start_y + sign * radius * cos(phi))
        sections = max(2, ceil(radius * abs(change) / STEP))
        arcs.append([(center[0] + sign * radius * sin(phi + change * j / sections),
                      center[1] - sign * radius * cos(phi + change * j / sections),
                      phi + change * j / sections)
                     for j in range(sections + 1)])
    route = []
    for i, arc in enumerate(arcs):
        route.extend(arc)
        x, y, _ = arc[-1]
        nx, ny, _ = arcs[(i + 1) % len(arcs)][0]
        phi = atan2(ny - y, nx - x)
        sections = max(1, ceil(hypot(nx - x, ny - y) / STEP))
        route.extend((x + (nx - x) * j / sections, y + (ny - y) * j / sections, phi)
                     for j in range(1, sections))
    return route


def mesh(route, z=0.001):
    # Each section has two edge vertices and a shared seam at the lap boundary.
    coords = []
    for x, y, heading in route:
        dx = -sin(heading) * WIDTH / 2
        dy = cos(heading) * WIDTH / 2
        coords.extend(((x - dx, y - dy, z), (x + dx, y + dy, z)))
    faces = []
    for i in range(len(route)):
        a = 2 * i
        b = (a + 2) % len(coords)
        faces.extend(((a, b, a + 1), (a + 1, b, b + 1)))
    vertices = ' '.join(f'{v:.7f}' for xyz in coords for v in xyz)
    indices = ' '.join(str(index) for triangle in faces for index in triangle)
    return f'''<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
  <asset><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>
  <library_geometries>
    <geometry id="stripe" name="stripe">
      <mesh>
        <source id="vertices">
          <float_array id="coords" count="{3 * len(coords)}">{vertices}</float_array>
          <technique_common><accessor source="#coords" count="{len(coords)}" stride="3">
            <param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>
          </accessor></technique_common>
        </source>
        <vertices id="positions"><input semantic="POSITION" source="#vertices"/></vertices>
        <triangles count="{len(faces)}"><input semantic="VERTEX" source="#positions" offset="0"/><p>{indices}</p></triangles>
      </mesh>
    </geometry>
  </library_geometries>
  <library_visual_scenes><visual_scene id="scene"><node id="track"><instance_geometry url="#stripe"/></node></visual_scene></library_visual_scenes>
  <scene><instance_visual_scene url="#scene"/></scene>
</COLLADA>
'''


def write_world(name, template):
    root = deepcopy(template)
    world = root.find('world')
    world.set('name', name)
    line = ET.SubElement(world, 'model', name='garis')
    ET.SubElement(line, 'static').text = 'true'
    link = ET.SubElement(line, 'link', name='pita')
    visual = ET.SubElement(link, 'visual', name='garis_hitam')
    collision = ET.SubElement(link, 'collision', name='pantulan_ir')
    for surface in (visual, collision):
        geometry = ET.SubElement(surface, 'geometry')
        ET.SubElement(ET.SubElement(geometry, 'mesh'), 'uri').text = f'model://lf_world/meshes/{name}.dae'
    material = ET.SubElement(visual, 'material')
    for field in ('ambient', 'diffuse'):
        ET.SubElement(material, field).text = '0.01 0.01 0.01 1'
    ET.SubElement(collision, 'laser_retro').text = '10'
    contact = ET.SubElement(ET.SubElement(collision, 'surface'), 'contact')
    ET.SubElement(contact, 'collide_without_contact').text = 'true'
    ET.indent(root)
    ET.ElementTree(root).write(WORLD / 'worlds' / f'{name}.world.sdf', encoding='UTF-8', xml_declaration=True)


if __name__ == '__main__':
    template = ET.parse(WORLD / 'worlds/lurus.world.sdf').getroot()
    world = template.find('world')
    world.remove(world.find("model[@name='garis_lurus']"))
    world.find("model[@name='ground']/link/visual/geometry/plane/size").text = '14 12'
    (WORLD / 'meshes').mkdir(exist_ok=True)
    (WORLD / 'track_data').mkdir(exist_ok=True)
    for name, (points, radii) in TRACKS.items():
        route = path(points, radii)
        (WORLD / 'meshes' / f'{name}.dae').write_text(mesh(route))
        write_world(name, template)
        with (WORLD / 'track_data' / f'{name}.csv').open('w', newline='') as out:
            writer = csv.writer(out)
            writer.writerow(('x_m', 'y_m'))
            writer.writerows((f'{x:.7f}', f'{y:.7f}') for x, y, _ in route)
