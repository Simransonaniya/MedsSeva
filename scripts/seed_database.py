"""
Seed the MongoDB database with demo tests, packages, and categories.

Usage (Windows PowerShell, from project root, venv activated):
    python scripts/seed_database.py

Safe to run multiple times - existing records (matched by id/package_id/name)
are not duplicated.
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.indexes import create_indexes  # noqa: E402
from app.db.mongodb import close_mongo_connection, connect_to_mongo, get_database  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename: str):
    with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
        return json.load(f)


async def seed_tests(db) -> None:
    tests = load_json("tests.json")
    inserted = 0
    for test in tests:
        test["is_demo_data"] = True
        existing = await db.tests.find_one({"id": test["id"]})
        if existing:
            await db.tests.update_one({"id": test["id"]}, {"$set": test})
        else:
            await db.tests.insert_one(test)
            inserted += 1

    current_ids = [t["id"] for t in tests]
    delete_result = await db.tests.delete_many({"id": {"$nin": current_ids}})
    print(f"Tests: {len(tests)} processed, {inserted} newly inserted, "
          f"{delete_result.deleted_count} stale tests removed.")


async def seed_packages(db) -> None:
    packages = load_json("packages.json")
    inserted = 0
    for package in packages:
        package["is_demo_data"] = True
        existing = await db.packages.find_one({"package_id": package["package_id"]})
        if existing:
            await db.packages.update_one({"package_id": package["package_id"]}, {"$set": package})
        else:
            await db.packages.insert_one(package)
            inserted += 1
    print(f"Packages: {len(packages)} processed, {inserted} newly inserted.")


async def seed_categories(db) -> None:
    categories = load_json("categories.json")
    inserted = 0
    for category in categories:
        existing = await db.categories.find_one({"name": category["name"]})
        if existing:
            await db.categories.update_one({"name": category["name"]}, {"$set": category})
        else:
            await db.categories.insert_one(category)
            inserted += 1
    print(f"Categories: {len(categories)} processed, {inserted} newly inserted.")


async def main() -> None:
    print("Connecting to MongoDB...")
    await connect_to_mongo()
    db = get_database()

    await create_indexes()
    await seed_categories(db)
    await seed_tests(db)
    await seed_packages(db)

    await close_mongo_connection()
    print("Seeding complete. All prices are DEMO DATA, not real-world prices.")


if __name__ == "__main__":
    asyncio.run(main())