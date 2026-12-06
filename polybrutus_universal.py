"""PolyBrutus Universal Geometry Engine V0.2.
Input: a closed polyhedral boundary mesh (3D vertices + ordered polygonal faces).
Stages: combinatorial recognition, metric reconstruction, orthogonal interval products.
"""
import argparse, json, math, itertools
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def connected_components(graph):
    unseen=set(range(len(graph))); count=0
    while unseen:
        count+=1; stack=[unseen.pop()]
        while stack:
            u=stack.pop()
            for v in graph[u]:
                if v in unseen: unseen.remove(v); stack.append(v)
    return count
def vertex_link_cycle_checks(vertex_count, faces):
    checks=[]
    for vertex in range(vertex_count):
        graph=defaultdict(set); link_edges=[]
        for face in faces:
            if vertex in face:
                i=face.index(vertex)
                a=face[i-1]; b=face[(i+1)%len(face)]
                edge=tuple(sorted((a,b)))
                link_edges.append(edge)
                graph[a].add(b); graph[b].add(a)
        if not graph:
            checks.append(False); continue
        nodes=set(graph); seen={next(iter(nodes))}; stack=list(seen)
        while stack:
            u=stack.pop()
            for w in graph[u]:
                if w not in seen: seen.add(w); stack.append(w)
        degrees_ok=all(len(graph[x])==2 for x in nodes)
        no_duplicate_link_edges=len(link_edges)==len(set(link_edges))
        checks.append(seen==nodes and degrees_ok and no_duplicate_link_edges)
    return all(checks), checks

def matrix_rank(matrix, tol=1e-9):
    a=[list(map(float,row)) for row in matrix]
    if not a: return 0
    m,n=len(a),len(a[0]); r=0
    for c in range(n):
        if r>=m: break
        pivot=max(range(r,m),key=lambda i:abs(a[i][c]))
        if abs(a[pivot][c])<=tol: continue
        a[r],a[pivot]=a[pivot],a[r]
        z=a[r][c]; a[r]=[x/z for x in a[r]]
        for i in range(m):
            if i!=r:
                z=a[i][c]
                if abs(z)>tol: a[i]=[x-z*y for x,y in zip(a[i],a[r])]
        r+=1
    return r

def analyze_mesh(name, vertex_count, faces, coordinates=None, tol=1e-8):
    v=int(vertex_count); faces=[list(map(int,f)) for f in faces]
    if v<4 or len(faces)<4: raise ValueError("A 3D polyhedron needs at least 4 vertices and 4 faces")
    edges=set(); edge_faces=defaultdict(list); neighbors=[set() for _ in range(v)]
    vertex_faces=[0]*v; face_sizes=[]
    for fi,face in enumerate(faces):
        if len(face)<3 or len(set(face))!=len(face): raise ValueError(f"Invalid face {fi}")
        if any(x<0 or x>=v for x in face): raise ValueError(f"Vertex index outside range in face {fi}")
        face_sizes.append(len(face))
        for x in face: vertex_faces[x]+=1
        for i,a in enumerate(face):
            b=face[(i+1)%len(face)]; edge=tuple(sorted((a,b)))
            if a==b: raise ValueError(f"Loop edge in face {fi}")
            edges.add(edge); edge_faces[edge].append(fi); neighbors[a].add(b); neighbors[b].add(a)
    e=len(edges); f=len(faces)
    p_hist=dict(sorted(Counter(face_sizes).items()))
    q_hist=dict(sorted(Counter(vertex_faces).items()))
    degree_hist=dict(sorted(Counter(len(x) for x in neighbors).items()))
    edge_incidence_hist=dict(sorted(Counter(len(x) for x in edge_faces.values()).items()))
    face_adjacency=sorted({tuple(sorted((a,b))) for linked in edge_faces.values() if len(linked)==2
                           for a,b in [linked]})
    euler=v-e+f
    edge_closed=all(len(x)==2 for x in edge_faces.values())
    all_vertices_used=all(vertex_faces[i]>0 and len(neighbors[i])>0 for i in range(v))
    connected=connected_components(neighbors)==1
    vertex_links_ok, vertex_link_per_vertex=vertex_link_cycle_checks(v,faces)
    closed_surface_mesh=edge_closed and vertex_links_ok
    p_uniform=len(p_hist)==1; q_uniform=len(q_hist)==1
    p=next(iter(p_hist)) if p_uniform else None
    q=next(iter(q_hist)) if q_uniform else None
    uniform_formula=None
    if p is not None and q is not None:
        delta=2*p+2*q-p*q
        vals=(Fraction(4*p,delta),Fraction(2*p*q,delta),Fraction(4*q,delta)) if delta else ()
        uniform_formula={"delta":delta,"V":str(vals[0]) if vals else None,
          "E":str(vals[1]) if vals else None,"F":str(vals[2]) if vals else None,
          "integer_counts":bool(vals and all(x.denominator==1 for x in vals))}
    result={"name":name,"V":v,"E":e,"F":f,"p":p,"q":q,
      "face_size_distribution":p_hist,"faces_per_vertex_distribution":q_hist,
      "vertex_degree_distribution":degree_hist,"edge_face_incidence_distribution":edge_incidence_hist,
      "edge_list":[list(x) for x in sorted(edges)],
      "vertex_adjacency":[sorted(x) for x in neighbors],
      "face_adjacency":[list(x) for x in face_adjacency],
      "euler_characteristic":euler,"connected_vertex_graph":connected,
      "all_vertices_used":all_vertices_used,"every_edge_in_exactly_two_faces":edge_closed,
      "all_vertex_links_are_single_cycles":vertex_links_ok,
      "vertex_link_checks":vertex_link_per_vertex,"closed_2_manifold_candidate":closed_surface_mesh,
      "uniform_pq_formula":uniform_formula,
      "incidence_checks":{"sum_face_sizes":sum(face_sizes),"equals_2E":sum(face_sizes)==2*e,
       "sum_faces_at_vertices":sum(vertex_faces),"incidence_sums_equal":sum(vertex_faces)==sum(face_sizes)},
      "combinatorial_signature":{"V":v,"E":e,"F":f,"face_size_distribution":p_hist,
       "faces_per_vertex_distribution":q_hist,"vertex_degree_distribution":degree_hist}}
    if coordinates is not None:
        pts=[tuple(map(float,x)) for x in coordinates]
        if len(pts)!=v or any(len(x)!=3 for x in pts): raise ValueError("Coordinates must contain V triples")
        lengths=[dot(sub(pts[a],pts[b]),sub(pts[a],pts[b])) for a,b in edges]
        length_hist=dict(sorted(Counter(round(x,9) for x in lengths).items()))
        face_geometry=[]; all_planar=True; all_support=True; all_face_convex=True
        for face in faces:
            xyz=[pts[i] for i in face]; origin=xyz[0]; normal=None
            for j in range(1,len(xyz)-1):
                candidate=cross(sub(xyz[j],origin),sub(xyz[j+1],origin))
                if norm(candidate)>tol: normal=candidate; break
            if normal is None: raise ValueError("Degenerate face")
            nn=norm(normal); unit=tuple(x/nn for x in normal)
            deviations=[abs(dot(sub(x,origin),unit)) for x in xyz]
            planar=max(deviations)<=tol
            all_planar &= planar
            signs=[dot(sub(x,origin),unit) for x in pts]
            pos=any(x>tol for x in signs); neg=any(x< -tol for x in signs)
            support=not (pos and neg); all_support &= support
            turns=[]
            for j in range(len(xyz)):
                a=sub(xyz[(j+1)%len(xyz)],xyz[j])
                b=sub(xyz[(j+2)%len(xyz)],xyz[(j+1)%len(xyz)])
                turns.append(dot(cross(a,b),unit))
            nonzero=[x for x in turns if abs(x)>tol]
            convex_face=bool(nonzero) and (all(x>0 for x in nonzero) or all(x<0 for x in nonzero))
            all_face_convex &= convex_face
            signed_area_twice=sum(dot(cross(sub(xyz[j],origin),sub(xyz[j+1],origin)),unit)
                                  for j in range(1,len(xyz)-1))
            face_area=abs(signed_area_twice)/2
            angles=[]
            for j,current in enumerate(xyz):
                u=sub(xyz[j-1],current); w=sub(xyz[(j+1)%len(xyz)],current)
                denom=norm(u)*norm(w)
                cosine=max(-1.0,min(1.0,dot(u,w)/denom)) if denom>tol else 1.0
                angles.append(round(math.degrees(math.acos(cosine)),9))
            face_geometry.append({"vertices":len(face),"planar":planar,
              "max_planarity_deviation":round(max(deviations),12),"supporting_plane":support,
              "convex_boundary_candidate":convex_face,"area":round(face_area,12),
              "interior_angles_degrees":angles})
        centroid=[sum(x[j] for x in pts)/v for j in range(3)]
        centered=[sub(x,centroid) for x in pts]
        gram=[[dot(a,b) for b in centered] for a in centered] if v<=30 else None
        distance_matrix=[[round(dot(sub(a,b),sub(a,b)),12) for b in pts] for a in pts] if v<=30 else None
        result["geometry"]={"coordinates_dimension":3,"edge_squared_length_distribution":length_hist,
          "centroid":[round(x,12) for x in centroid],"face_geometry":face_geometry,
          "all_faces_planar":all_planar,"all_face_planes_support_vertices":all_support,
          "all_face_boundaries_convex_candidate":all_face_convex,
          "convexity_candidate":bool(closed_surface_mesh and connected and all_planar and all_support and all_face_convex),
          "centered_gram_rank":matrix_rank(gram) if gram is not None else None,
          "centered_gram_matrix":gram,"pairwise_squared_distance_matrix":distance_matrix}
    return result

def product_f_vector(base, heights):
    k=len(heights); d=3+k
    base_f={0:base["V"],1:base["E"],2:base["F"],3:1}
    cube_f={j:(2**(k-j))*comb(k,j) for j in range(k)}
    cube_f[k]=1
    fvec=[]
    for r in range(d):
        fvec.append(sum(a_count*b_count for i,a_count in base_f.items()
                        for j,b_count in cube_f.items() if i+j==r))
    euler=sum(((-1)**i)*x for i,x in enumerate(fvec))
    return {"dimension":d,"extension_axes":k,"heights":list(heights),
      "f_vector":fvec,"vertices":fvec[0],"edges":fvec[1],"facets":fvec[-1],
      "boundary_euler_characteristic":euler,
      "expected_boundary_euler_characteristic":1+(-1)**(d-1),
      "euler_check":euler==1+(-1)**(d-1),
      "vertex_formula":"V_D = V_3 * 2^k",
      "edge_formula":"E_D = E_3 * 2^k + V_3 * k * 2^(k-1) (k>=1)",
      "distance_formula":"d^2 = ||x_i-x_j||^2 + sum h_r^2*(epsilon_r-delta_r)^2"}

def materialize_product_points(coordinates, heights, limit=10000):
    count=len(coordinates)*(2**len(heights))
    if count>limit: raise ValueError(f"Refusing to materialize {count} points; limit is {limit}")
    return [list(map(float,p))+[float(h)*bit for h,bit in zip(heights,bits)]
            for p in coordinates for bits in itertools.product((0,1),repeat=len(heights))]

def make_report(mesh, extension_dimension=None, height=1.0, materialize_limit=10000, heights=None):
    result=analyze_mesh(mesh["name"],len(mesh["vertices"]) if mesh.get("vertices") is not None else mesh["vertex_count"],
                        mesh["faces"],mesh.get("vertices"))
    if extension_dimension is not None:
        if extension_dimension<3: raise ValueError("Extension dimension must be >= 3")
        k=extension_dimension-3
        axis_heights=[float(x) for x in heights] if heights is not None else [float(height)]*k
        if len(axis_heights)!=k or any(x<=0 for x in axis_heights):
            raise ValueError(f"Provide exactly {k} positive axis heights")
        ext=product_f_vector(result,axis_heights)
        if mesh.get("vertices") is not None and result["V"]*(2**k)<=materialize_limit:
            ext["materialized_vertices"]=materialize_product_points(mesh["vertices"],axis_heights,materialize_limit)
        else:
            ext["materialized_vertices"]=None
            ext["materialization_note"]="Symbolic only; vertex list exceeds configured limit or base coordinates are absent."
        result["orthogonal_product_extension"]=ext
    return result

def main():
    ap=argparse.ArgumentParser(description="Recognize a 3D polyhedral mesh and extend it by orthogonal intervals.")
    ap.add_argument("--input",required=True,help="JSON mesh with name, vertices or vertex_count, and faces")
    ap.add_argument("--extend-dimension",type=int,default=None,help="Target dimension D >= 3")
    ap.add_argument("--height",type=float,default=1.0,help="Common interval length for each added orthogonal axis")
    ap.add_argument("--heights",default=None,help="Optional comma-separated per-axis lengths; must contain D-3 positive values")
    ap.add_argument("--materialize-limit",type=int,default=10000)
    ap.add_argument("--output",default=None)
    args=ap.parse_args()
    mesh=json.loads(Path(args.input).read_text(encoding="utf-8"))
    axis_heights=[float(x.strip()) for x in args.heights.split(",")] if args.heights else None
    result=make_report(mesh,args.extend_dimension,args.height,args.materialize_limit,axis_heights)
    output=json.dumps(result,indent=2,ensure_ascii=False)
    if args.output: Path(args.output).write_text(output+"\n",encoding="utf-8")
    print(output)

if __name__=="__main__": main()
