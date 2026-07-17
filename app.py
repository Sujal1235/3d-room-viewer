import streamlit as st
from PIL import Image
import base64
from io import BytesIO

st.set_page_config(page_title="3D Room Viewer", page_icon="🏠", layout="wide")
st.title("🏠 3D Room Viewer from 6 Photos")
st.markdown("Upload front, back, left, right, ceiling, and floor images")

col1, col2, col3 = st.columns(3)
with col1:
    front = st.file_uploader("Front", type=['jpg','png','jpeg'])
    back = st.file_uploader("Back", type=['jpg','png','jpeg'])
with col2:
    left = st.file_uploader("Left", type=['jpg','png','jpeg'])
    right = st.file_uploader("Right", type=['jpg','png','jpeg'])
with col3:
    ceiling = st.file_uploader("Ceiling", type=['jpg','png','jpeg'])
    floor = st.file_uploader("Floor", type=['jpg','png','jpeg'])

def image_to_base64(uploaded_file):
    image = Image.open(uploaded_file)
    image.thumbnail((1024, 1024))
    buffered = BytesIO()
    image.save(buffered, format="JPEG", quality=85)
    return base64.b64encode(buffered.getvalue()).decode()

if all([front, back, left, right, ceiling, floor]):
    st.success("✅ All images uploaded! Building your 3D room...")
    images_b64 = {k: image_to_base64(v) for k,v in zip(['right','left','ceiling','floor','front','back'], [right,left,ceiling,floor,front,back])}
    html = f"""
    <!DOCTYPE html>
    <html><head><style>body{{margin:0;overflow:hidden;background:#1a1a1a;}}</style></head>
    <body>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script>
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth/window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    document.body.appendChild(renderer.domElement);
    const geo = new THREE.BoxGeometry(10,10,10);
    const tex = {{
        right: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["right"]}'),
        left: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["left"]}'),
        up: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["ceiling"]}'),
        down: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["floor"]}'),
        front: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["front"]}'),
        back: new THREE.TextureLoader().load('data:image/jpeg;base64,{images_b64["back"]}')
    }};
    const mats = [
        new THREE.MeshBasicMaterial({{map: tex.right, side: THREE.BackSide}}),
        new THREE.MeshBasicMaterial({{map: tex.left, side: THREE.BackSide}}),
        new THREE.MeshBasicMaterial({{map: tex.up, side: THREE.BackSide}}),
        new THREE.MeshBasicMaterial({{map: tex.down, side: THREE.BackSide}}),
        new THREE.MeshBasicMaterial({{map: tex.front, side: THREE.BackSide}}),
        new THREE.MeshBasicMaterial({{map: tex.back, side: THREE.BackSide}})
    ];
    const cube = new THREE.Mesh(geo, mats);
    scene.add(cube);
    camera.position.set(0,0,0.1);
    let isDragging = false, prev = {{x:0,y:0}}, rot = {{x:0,y:0}};
    renderer.domElement.addEventListener('mousedown', e => {{isDragging=true; prev={{x:e.clientX,y:e.clientY}};}});
    window.addEventListener('mouseup', ()=>{{isDragging=false;}});
    window.addEventListener('mousemove', e => {{
        if(!isDragging) return;
        const dx = e.clientX - prev.x, dy = e.clientY - prev.y;
        rot.y += dx*0.005; rot.x += dy*0.005;
        rot.x = Math.max(-Math.PI/2, Math.min(Math.PI/2, rot.x));
        prev = {{x:e.clientX,y:e.clientY}};
    }});
    let zoom = 0.1;
    renderer.domElement.addEventListener('wheel', e => {{
        zoom += e.deltaY*0.001;
        zoom = Math.max(0.01, Math.min(0.5, zoom));
        camera.position.z = zoom;
    }});
    function animate() {{
        requestAnimationFrame(animate);
        cube.rotation.x = rot.x;
        cube.rotation.y = rot.y;
        renderer.render(scene, camera);
    }}
    animate();
    window.addEventListener('resize', ()=>{{
        camera.aspect = window.innerWidth/window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }});
    </script>
    </body></html>
    """
    st.components.v1.html(html, height=600)
else:
    st.info("📤 Please upload all 6 images.")