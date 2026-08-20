import os

routers = [
    "agents", "evaluations", "failures", "regression", 
    "replay", "runs", "scenarios"
]

base_dir = r"c:\Users\Utkarsh Kumar\Desktop\PROJECTS\RELIQ\backend\app\api"

for name in routers:
    content = f"""from fastapi import APIRouter\n\nrouter = APIRouter(prefix="/{name}", tags=["{name}"])\n"""
    path = os.path.join(base_dir, f"{name}.py")
    with open(path, "w") as f:
        f.write(content)

print("Routers created.")
