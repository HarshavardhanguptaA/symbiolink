from google.cloud import firestore

db = firestore.Client(project='symbiolink-demo')

network = list(db.collection('symbiosis_network').stream())
print(f'Factories: {len(network)}')

waste_streams = 0
demands = 0
for doc in network:
    data = doc.to_dict()
    waste_streams += len(data.get('waste_streams', []))
    demands += len(data.get('material_demands', []))

print(f'Waste Streams: {waste_streams}')
print(f'Material Demands: {demands}')

pathways = list(db.collection('transformation_pathways').stream())
print(f'Pathways: {len(pathways)}')

evidence = list(db.collection('evidence_records').stream())
print(f'Evidence Records: {len(evidence)}')

app_reqs = list(db.collection('application_requirements').stream())
print(f'Application Requirements: {len(app_reqs)}')

print('--- Evidence Breakdown ---')
for e in evidence:
    data = e.to_dict()
    print(f"ID: {e.id}, Title: {data.get('title')}, Status: {data.get('evidence_status')}, Usable: {data.get('usable_for_recommendation')}, DOI: {data.get('source_metadata', {}).get('doi')}")

print('--- Pathway Breakdown ---')
for p in pathways:
    data = p.to_dict()
    print(f"ID: {p.id}, Input: {data.get('input_material')}, Output: {data.get('output_material')}, Source: {data.get('source_type')}, Usable: {data.get('usable_for_recommendation')}, Ev IDs: {data.get('evidence_ids', [])}")
