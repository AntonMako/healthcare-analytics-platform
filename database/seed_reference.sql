INSERT INTO regions(name) VALUES ('North'), ('South'), ('East'), ('West'), ('Central')
ON CONFLICT (name) DO NOTHING;
INSERT INTO departments(name, department_type, capacity) VALUES
('Emergency','Acute',60), ('Cardiology','Specialty',45), ('General Medicine','Inpatient',90),
('Orthopaedics','Specialty',40), ('Oncology','Specialty',35), ('Paediatrics','Specialty',50),
('Neurology','Specialty',35), ('ICU','Critical Care',30)
ON CONFLICT (name) DO NOTHING;

