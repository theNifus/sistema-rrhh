from datetime import date, datetime, timedelta
from app.database import engine, Base, SessionLocal
from app.models.user import User
from app.models.employee import Employee
from app.models.license import EmployeeLicense
from app.models.document import EmployeeDocument
from app.models.overtime import EmployeeOvertime
from app.models.event import EmployeeEvent
from app.models.setting import SystemSetting
from app.models import forum
from app.security import get_password_hash
from app.employee_migration import migrate_employee_identity
from app.permission_migration import migrate_user_permissions
from app.config import DATA_DIR

def init_database():
    migrate_user_permissions(DATA_DIR / 'rrhh.db')
    Base.metadata.create_all(bind=engine)
    migrate_employee_identity(DATA_DIR / 'rrhh.db')

    db = SessionLocal()
    try:
        # 1. Create Default Users for all sectors
        if db.query(User).count() == 0:
            users_to_create = [
                User(
                    username="admin",
                    full_name="Administrador General",
                    email="admin@emergencias.local",
                    hashed_password=get_password_hash("admin123"),
                    role="admin",
                    sector="RRHH",
                    base_operativa="Todas",
                    is_active=True,
                ),
                User(
                    username="rrhh",
                    full_name="Coordinación de RRHH",
                    email="rrhh@emergencias.local",
                    hashed_password=get_password_hash("rrhh123"),
                    role="rrhh",
                    sector="RRHH",
                    base_operativa="Todas",
                    is_active=True,
                ),
                User(
                    username="choferes",
                    full_name="Sector Móviles y Choferes",
                    email="choferes@emergencias.local",
                    hashed_password=get_password_hash("chofer123"),
                    role="choferes",
                    sector="Choferes",
                    base_operativa="Base Operativa 1",
                    is_active=True,
                ),
                User(
                    username="medicos",
                    full_name="Coordinación Médica",
                    email="medicos@emergencias.local",
                    hashed_password=get_password_hash("medico123"),
                    role="medicos",
                    sector="Médicos",
                    base_operativa="Todas",
                    is_active=True,
                ),
                User(
                    username="enfermeros",
                    full_name="Sector Enfermería",
                    email="enfermeros@emergencias.local",
                    hashed_password=get_password_hash("enfermero123"),
                    role="enfermeros",
                    sector="Enfermeros",
                    base_operativa="Base Operativa 2",
                    is_active=True,
                ),
                User(
                    username="radio",
                    full_name="Despacho y Radioperadores",
                    email="despacho@emergencias.local",
                    hashed_password=get_password_hash("radio123"),
                    role="radioperadores",
                    sector="Radioperadores",
                    base_operativa="Todas",
                    is_active=True,
                ),
                User(
                    username="adminis",
                    full_name="Sector Administración",
                    email="administracion@emergencias.local",
                    hashed_password=get_password_hash("adminis123"),
                    role="administracion",
                    sector="Administración",
                    base_operativa="Todas",
                    is_active=True,
                ),
                User(
                    username="consulta",
                    full_name="Solo Consulta",
                    email="consulta@emergencias.local",
                    hashed_password=get_password_hash("consulta123"),
                    role="viewer",
                    sector="General",
                    base_operativa="Todas",
                    is_active=True,
                ),
            ]
            db.add_all(users_to_create)
            db.commit()

        # 2. Seed Realistic Employees matching healthcare & emergency services
        today = date.today()
        if db.query(Employee).count() == 0:
            sample_employees = [
                # Chofer de ambulancia (Base 1)
                Employee(
                    legajo="CHF-101",
                    document_number="34882190",
                    first_name="Esteban",
                    last_name="Gómez",
                    gender="Masculino",
                    birth_date=date(1989, 4, 12),
                    nationality="Argentina",
                    marital_status="Casado/a",
                    base_operativa="Base Operativa 1",
                    sector="Choferes",
                    professional_license_number="LIC-D3-98214",
                    professional_license_category="D3 (Vehículos de Emergencia)",
                    professional_license_expiry=today + timedelta(days=25), # Vence en 25 días
                    phone="+54 9 11 4455-1122",
                    work_email="egomez@emergencias.local",
                    personal_email="esteban.gomez89@gmail.com",
                    address="Av. San Martín 1540",
                    city="San Martín",
                    emergency_contact_name="Lorena Silva",
                    emergency_contact_phone="+54 9 11 9988-3344",
                    emergency_contact_relationship="Cónyuge",
                    job_title="Conductor de Unidad de Terapia Intensiva Móvil (UTIM)",
                    department="Operaciones de Emergencia",
                    manager="Coordinación de Flota",
                    hire_date=date(2020, 2, 1),
                    contract_type="Indeterminado",
                    work_schedule="Guardia 24x48 hs",
                    salary=1150000.0,
                    health_insurance="OSDE",
                    status="Activo",
                    notes="Chofer titular Móvil 04. Curso de manejo defensivo y soporte vital al día.",
                ),
                # Médico de Guardia (Base 1)
                Employee(
                    legajo="MED-201",
                    document_number="31224551",
                    first_name="Mariana",
                    last_name="Rossi",
                    gender="Femenino",
                    birth_date=date(1985, 10, 20),
                    nationality="Argentina",
                    marital_status="Soltero/a",
                    base_operativa="Base Operativa 1",
                    sector="Médicos",
                    professional_license_number="MN-145892 / MP-44211",
                    professional_license_category="Especialista en Emergentología",
                    professional_license_expiry=today + timedelta(days=365),
                    phone="+54 9 11 6677-8899",
                    work_email="mrossi@emergencias.local",
                    personal_email="dra.rossi@yahoo.com",
                    address="Calle Juramento 2300",
                    city="CABA",
                    emergency_contact_name="Claudia Rossi",
                    emergency_contact_phone="+54 9 11 3344-5566",
                    emergency_contact_relationship="Hermana",
                    job_title="Médica Emergentóloga de Guardia",
                    department="Cuerpo Médico",
                    manager="Dirección Médica",
                    hire_date=date(2018, 5, 15),
                    contract_type="Indeterminado",
                    work_schedule="Guardia 24 hs (Jueves)",
                    salary=1980000.0,
                    health_insurance="Swiss Medical",
                    status="Activo",
                    notes="Médica de guardia Base 1. Cumpleaños el 20 de Octubre.",
                ),
                # Enfermero (Base 2)
                Employee(
                    legajo="ENF-301",
                    document_number="37994412",
                    first_name="Rodrigo",
                    last_name="Carrizo",
                    gender="Masculino",
                    birth_date=date(1993, 8, 14),
                    nationality="Argentina",
                    marital_status="Soltero/a",
                    base_operativa="Base Operativa 2",
                    sector="Enfermeros",
                    professional_license_number="MN-88412",
                    professional_license_category="Licenciado en Enfermería",
                    professional_license_expiry=today + timedelta(days=180),
                    phone="+54 9 11 7766-5544",
                    work_email="rcarrizo@emergencias.local",
                    personal_email="rodrigo.carrizo@gmail.com",
                    address="Av. Maipú 850",
                    city="Vicente López",
                    emergency_contact_name="Marta Gómez",
                    emergency_contact_phone="+54 9 11 2211-3344",
                    emergency_contact_relationship="Madre",
                    job_title="Enfermero de UTIM",
                    department="Enfermería Prehospitalaria",
                    manager="Supervisión de Enfermería",
                    hire_date=date(2021, 9, 1),
                    contract_type="Indeterminado",
                    work_schedule="Guardia 12x36 hs",
                    salary=1250000.0,
                    health_insurance="OSDE",
                    status="Activo",
                    notes="Licencia por examen universitario.",
                ),
                # Radioperador / Despachador de Emergencias (Base Central)
                Employee(
                    legajo="RAD-401",
                    document_number="39112288",
                    first_name="Camila",
                    last_name="Sosa",
                    gender="Femenino",
                    birth_date=date(1995, 11, 30),
                    nationality="Argentina",
                    marital_status="Soltero/a",
                    base_operativa="Base Operativa 1",
                    sector="Radioperadores",
                    professional_license_number="OPER-004",
                    professional_license_category="Operador Certificado Sistema CAD",
                    professional_license_expiry=today + timedelta(days=400),
                    phone="+54 9 11 3322-9988",
                    work_email="csosa@emergencias.local",
                    personal_email="camila.sosa@gmail.com",
                    address="Calle Laprida 120",
                    city="CABA",
                    emergency_contact_name="Juan Sosa",
                    emergency_contact_phone="+54 9 11 4455-6677",
                    emergency_contact_relationship="Padre",
                    job_title="Radioperadora / Despachadora de Emergencias",
                    department="Centro Regulador / Despacho",
                    manager="Jefatura de Central",
                    hire_date=date(2022, 3, 10),
                    contract_type="Indeterminado",
                    work_schedule="Turno Mañana (07:00 a 15:00)",
                    salary=1050000.0,
                    health_insurance="Swiss Medical",
                    status="Activo",
                    notes="Despacho de unidades y coordinación con SAME / Policía.",
                ),
                # RRHH / Administración
                Employee(
                    legajo="ADM-501",
                    document_number="33118990",
                    first_name="Martín",
                    last_name="Alonso",
                    gender="Masculino",
                    birth_date=date(1987, 6, 25),
                    nationality="Argentina",
                    marital_status="Casado/a",
                    base_operativa="Base Operativa 1",
                    sector="RRHH",
                    professional_license_number=None,
                    phone="+54 9 11 5544-2211",
                    work_email="malonso@emergencias.local",
                    personal_email="martin.alonso@gmail.com",
                    address="Av. Callao 1420",
                    city="CABA",
                    emergency_contact_name="Valeria Paz",
                    emergency_contact_phone="+54 9 11 7788-9900",
                    emergency_contact_relationship="Cónyuge",
                    job_title="Responsable de Recursos Humanos",
                    department="Recursos Humanos",
                    manager="Gerencia General",
                    hire_date=date(2017, 1, 10),
                    contract_type="Indeterminado",
                    work_schedule="09:00 a 18:00 L a V",
                    salary=1600000.0,
                    health_insurance="OSDE",
                    status="Activo",
                    notes="Administración integral de legajos, convenios y nómina.",
                ),
            ]
            db.add_all(sample_employees)
            db.commit()

            for emp in sample_employees:
                db.refresh(emp)

            # Sample license for Carrizo (Enfermero)
            sample_license = EmployeeLicense(
                employee_id=sample_employees[2].id, # Rodrigo Carrizo
                license_type="Estudio / Examen",
                start_date=today - timedelta(days=1),
                end_date=today + timedelta(days=2),
                days_count=4,
                reason="Materia: Farmacología en Cuidados Críticos",
                status="Aprobada",
                approved_by="Martín Alonso",
            )
            db.add(sample_license)

            # Sample overtime for Chofer Esteban Gomez
            sample_ot = EmployeeOvertime(
                employee_id=sample_employees[0].id, # Esteban Gomez
                date=today - timedelta(days=3),
                period=today.strftime("%Y-%m"),
                hours_50=4.0,
                hours_100=2.0,
                reason="Extensión de guardia por incidente múltiple en vía pública.",
                status="Aprobada",
                approved_by="Martín Alonso",
            )
            db.add(sample_ot)

            # Sample Event: EPP delivery for driver
            sample_ev = EmployeeEvent(
                employee_id=sample_employees[0].id,
                event_type="Entrega de EPP / Indumentaria",
                title="Entrega de campera reflectiva de alta visibilidad y calzado dielectrico",
                description="Entrega reglamentaria anual de campera reflectiva norma IRAM y calzado de seguridad talle 42.",
                date=today - timedelta(days=15),
                registered_by="Martín Alonso",
            )
            db.add(sample_ev)

            db.commit()

        # Settings
        if not db.query(SystemSetting).filter(SystemSetting.key == "company_name").first():
            db.add(SystemSetting(key="company_name", value="Servicio de Emergencias Médicas", description="Nombre de la institución"))
        db.commit()

    finally:
        db.close()


