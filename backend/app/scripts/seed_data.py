from datetime import date, timedelta
from app.core.database import SessionLocal, Base, engine
from app.domain.canonical_parser import compute_payload_hash
from app.domain.models.manufacturer import Manufacturer
from app.domain.models.product import Product, LabelReference
from app.domain.models.batch import Batch


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if already seeded
        if db.query(Manufacturer).first():
            print("Database already contains seed data.")
            return

        print("Seeding database with test products and batches...")

        # 1. Seed Manufacturers
        mfg1 = Manufacturer(
            id="mfg-001",
            name="AgriCrop India Ltd",
            api_key="mfg_key_kisanguard_123",
        )
        mfg2 = Manufacturer(
            id="mfg-002",
            name="BioProtect Sciences",
            api_key="mfg_key_bioprotect_456",
        )
        db.add_all([mfg1, mfg2])
        db.commit()

        # 2. Seed Products
        p1 = Product(
            id="prod-100",
            manufacturer_id="mfg-001",
            regulatory_id="CIB-REG-2026-991",
            display_name="KisanGuard Chlorpyrifos 50% EC",
            brand_name="KisanGuard",
            reference_image_url="http://localhost:8000/static/uploads/ref_kisanguard.jpg",
        )
        p2 = Product(
            id="prod-200",
            manufacturer_id="mfg-002",
            regulatory_id="CIB-REG-2026-882",
            display_name="BioNeem Care Organic Insecticide",
            brand_name="BioNeem",
            reference_image_url="http://localhost:8000/static/uploads/ref_bioneem.jpg",
        )
        p3 = Product(
            id="prod-300",
            manufacturer_id="mfg-001",
            regulatory_id="CIB-REG-2026-773",
            display_name="AgroShield Mancozeb 75% WP",
            brand_name="AgroShield",
            reference_image_url="http://localhost:8000/static/uploads/ref_agroshield.jpg",
        )
        p4 = Product(
            id="prod-400",
            manufacturer_id="mfg-001",
            regulatory_id="CIB-REG-2026-664",
            display_name="CropSafe Imidacloprid 17.8% SL",
            brand_name="CropSafe",
            reference_image_url="http://localhost:8000/static/uploads/ref_cropsafe.jpg",
        )

        p5 = Product(
            id="prod-500",
            manufacturer_id="mfg-002",
            regulatory_id="CIB-REG-2026-553",
            display_name="BioShield Neem Oil Insecticide",
            brand_name="BioShield",
            reference_image_url="http://localhost:8000/static/uploads/ref_bioshield.jpg",
        )

        p6 = Product(
            id="prod-600",
            manufacturer_id="mfg-001",
            regulatory_id="CIB-REG-2026-442",
            display_name="AgriMax Carbendazim 50% WP",
            brand_name="AgriMax",
            reference_image_url="http://localhost:8000/static/uploads/ref_agrimax.jpg",
        )

        p7 = Product(
            id="prod-700",
            manufacturer_id="mfg-002",
            regulatory_id="CIB-REG-2026-331",
            display_name="GreenGuard Mancozeb 75% WP",
            brand_name="GreenGuard",
            reference_image_url="http://localhost:8000/static/uploads/ref_greenguard.jpg",
        )

        p8 = Product(
            id="prod-800",
            manufacturer_id="mfg-001",
            regulatory_id="CIB-REG-2026-220",
            display_name="FarmShield Lambda Cyhalothrin 5% EC",
            brand_name="FarmShield",
            reference_image_url="http://localhost:8000/static/uploads/ref_farmshield.jpg",
        )

        db.add_all([p1, p2, p3, p4, p5, p6, p7, p8])
        db.commit()
        

        # 3. Seed Batches
        today = date.today()
        future_date = today + timedelta(days=730)
        past_date = today - timedelta(days=30)

        # Authentic Active Batches
        b1_payload = "CPD:mfg-001:prod-100:B2026-001"
        b1 = Batch(
            id="batch-001",
            manufacturer_id="mfg-001",
            product_id="prod-100",
            batch_number="B2026-001",
            registration_number="CIB-REG-2026-991",
            mfg_date=today - timedelta(days=90),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b1_payload),
            qr_payload=b1_payload,
        )

        b2_payload = "CPD:mfg-002:prod-200:B2026-002"
        b2 = Batch(
            id="batch-002",
            manufacturer_id="mfg-002",
            product_id="prod-200",
            batch_number="B2026-002",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=60),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b2_payload),
            qr_payload=b2_payload,
        )

        # Expired Batch
        b3_payload = "CPD:mfg-001:prod-300:B2024-EXP"
        b3 = Batch(
            id="batch-003",
            manufacturer_id="mfg-001",
            product_id="prod-300",
            batch_number="B2024-EXP",
            registration_number="CIB-REG-2026-773",
            mfg_date=today - timedelta(days=800),
            expiry_date=past_date,
            status="expired",
            qr_payload_hash=compute_payload_hash(b3_payload),
            qr_payload=b3_payload,
        )

        # Revoked Batch
        b4_payload = "CPD:mfg-001:prod-100:B2026-REVOKED"
        b4 = Batch(
            id="batch-004",
            manufacturer_id="mfg-001",
            product_id="prod-100",
            batch_number="B2026-REVOKED",
            registration_number="CIB-REG-2026-991",
            mfg_date=today - timedelta(days=120),
            expiry_date=future_date,
            status="revoked",
            qr_payload_hash=compute_payload_hash(b4_payload),
            qr_payload=b4_payload,
        )

        b5_payload = "CPD:mfg-002:prod-:B2026-002"
        b5 = Batch(
            id="batch-005",
            manufacturer_id="mfg-002",
            product_id="prod-500",
            batch_number="B2026-002",
            registration_number="CIB-REG-2026-553",
            mfg_date=today - timedelta(days=15),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b5_payload),
            qr_payload=b5_payload,
        )
        
        b6_payload = "CPD:mfg-003:prod-100:B2024-EXP"
        b6 = Batch(
            id="batch-006",
            manufacturer_id="mfg-003",
            product_id="prod-100",
            batch_number="B2024-EXP",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=800),
            expiry_date=future_date,
            status="expired",
            qr_payload_hash=compute_payload_hash(b6_payload),
            qr_payload=b6_payload,
        )
        b7_payload = "CPD:mfg-001:prod-400:B2026-001"
        b7 = Batch(
            id="batch-007",
            manufacturer_id="mfg-001",
            product_id="prod-400",
            batch_number="B2026-001",
            registration_number="CIB-REG-2026-664",
            mfg_date=today - timedelta(days=90),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b7_payload),
            qr_payload=b7_payload,
        )
        b8_payload = "CPD:mfg-003:prod-100:B2026-REVOKED"
        b8 = Batch(
            id="batch-008",
            manufacturer_id="mfg-003",
            product_id="prod-100",
            batch_number="B2026-REVOKED",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=400),
            expiry_date=future_date,
            status="revoked",
            qr_payload_hash=compute_payload_hash(b8_payload),
            qr_payload=b8_payload,
        )

        b9_payload = "CPD:mfg-003:prod-200:B2026-001"
        b9 = Batch(
            id="batch-009",
            manufacturer_id="mfg-003",
            product_id="prod-200",
            batch_number="B2026-001",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=500),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b9_payload),
            qr_payload=b9_payload,
        )

        b10_payload = "CPD:mfg-003:prod-300:B2026-002"
        b10 = Batch(
            id="batch-0010",
            manufacturer_id="mfg-003",
            product_id="prod-300",
            batch_number="B2026-002",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=500),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b10_payload),
            qr_payload=b10_payload,
        )

        b11_payload = "CPD:mfg-003:prod-100:B2024-EXP"
        b11= Batch(
            id="batch-0011",
            manufacturer_id="mfg-003",
            product_id="prod-100",
            batch_number="B2024-EXP",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=800),
            expiry_date=future_date,
            status="expired",
            qr_payload_hash=compute_payload_hash(b11_payload),
            qr_payload=b11_payload,
        )

        b12_payload = "CPD:mfg-003:prod-200:B2026-REVOKED"
        b12 = Batch(
            id="batch-0012",
            manufacturer_id="mfg-003",
            product_id="prod-200",
            batch_number="B2026-REVOKED",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=500),
            expiry_date=future_date,
            status="revoked",
            qr_payload_hash=compute_payload_hash(b12_payload),
            qr_payload=b12_payload,
        )

        b13_payload = "CPD:mfg-003:prod-300:B2026-003"
        b13 = Batch(
            id="batch-0013",
            manufacturer_id="mfg-003",
            product_id="prod-300",
            batch_number="B2026-003",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=500),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b13_payload),
            qr_payload=b13_payload,
        )

        b14_payload = "CPD:mfg-003:prod-100:B2026-005"
        b14 = Batch(
            id="batch-0014",
            manufacturer_id="mfg-003",
            product_id="prod-100",
            batch_number="B2026-005",
            registration_number="CIB-REG-2026-882",
            mfg_date=today - timedelta(days=500),
            expiry_date=future_date,
            status="active",
            qr_payload_hash=compute_payload_hash(b14_payload),
            qr_payload=b14_payload,
        )
        

        

        db.add_all([b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14])
        db.commit()

        print("Database successfully seeded!")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()


        