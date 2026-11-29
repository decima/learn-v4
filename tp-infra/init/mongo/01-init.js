const studentPassword = process.env.MONGO_STUDENT_PASSWORD || "tp_students_2026";

db = db.getSiblingDB("admin");

if (!db.getUser("students")) {
  db.createUser({
    user: "students",
    pwd: studentPassword,
    roles: [
      { role: "readWriteAnyDatabase", db: "admin" },
      { role: "dbAdminAnyDatabase", db: "admin" }
    ]
  });
}
