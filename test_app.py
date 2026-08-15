"""
Automated checks for the Electronic Voting Machine simulation.

Run with:
    python test_app.py
"""

import os
import sys

TEST_DB = "test_evm.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as evm_app
evm_app.DB_PATH = TEST_DB
evm_app.init_db()

passed = 0
failed = 0


def check(label, condition):
    global passed, failed
    if condition:
        print(f"  PASS  {label}")
        passed += 1
    else:
        print(f"  FAIL  {label}")
        failed += 1


def main():
    client = evm_app.app.test_client()

    print("\n1. Dashboard loads, election starts closed")
    r = client.get("/")
    check("GET / returns 200", r.status_code == 200)
    conn = evm_app.get_db()
    check("Election starts closed", evm_app.election_is_open(conn) is False)
    conn.close()

    print("\n2. Voting rejected while election is closed")
    r = client.post("/vote/verify", data={"voter_id": "V-1001"})
    check("Verify rejected before any voters exist / election closed", r.status_code in (403, 404))

    print("\n3. Cannot open election with fewer than 2 candidates")
    r = client.post("/admin/election/open", follow_redirects=True)
    conn = evm_app.get_db()
    check("Election still closed with 0 candidates", evm_app.election_is_open(conn) is False)
    conn.close()

    print("\n4. Add candidates and voters")
    client.post("/admin/candidates", data={"name": "Alice", "party": "Green Party"})
    client.post("/admin/candidates", data={"name": "Bob", "party": "Blue Party"})
    client.post("/admin/voters", data={"voter_id": "V-1001", "voter_name": "Test Voter One"})
    client.post("/admin/voters", data={"voter_id": "V-1002", "voter_name": "Test Voter Two"})
    conn = evm_app.get_db()
    n_candidates = conn.execute("SELECT COUNT(*) AS c FROM candidates").fetchone()["c"]
    n_voters = conn.execute("SELECT COUNT(*) AS c FROM voters").fetchone()["c"]
    conn.close()
    check("2 candidates added", n_candidates == 2)
    check("2 voters registered", n_voters == 2)

    print("\n5. Duplicate voter ID rejected")
    r = client.post("/admin/voters", data={"voter_id": "V-1001", "voter_name": "Duplicate"}, follow_redirects=True)
    check("Duplicate voter registration does not crash", r.status_code == 200)
    check("Duplicate voter flashes an error", b"already registered" in r.data)

    print("\n6. Open election now succeeds")
    client.post("/admin/election/open")
    conn = evm_app.get_db()
    check("Election is now open", evm_app.election_is_open(conn) is True)
    candidates = conn.execute("SELECT * FROM candidates ORDER BY id").fetchall()
    conn.close()
    candidate_id = candidates[0]["id"]

    print("\n7. Unregistered voter ID rejected")
    r = client.post("/vote/verify", data={"voter_id": "V-9999"})
    check("Unregistered voter returns 404", r.status_code == 404)

    print("\n8. Registered voter verifies successfully")
    r = client.post("/vote/verify", data={"voter_id": "V-1001"})
    data = r.get_json()
    check("Verification succeeds", r.status_code == 200 and data["ok"])
    check("Correct voter name returned", data["name"] == "Test Voter One")

    print("\n9. Cast a vote")
    r = client.post("/vote/cast", data={"voter_id": "V-1001", "candidate_id": str(candidate_id)})
    data = r.get_json()
    check("Vote cast successfully", r.status_code == 200 and data["ok"])

    print("\n10. Same voter cannot vote twice")
    r = client.post("/vote/verify", data={"voter_id": "V-1001"})
    check("Second verify attempt rejected", r.status_code == 403)
    r = client.post("/vote/cast", data={"voter_id": "V-1001", "candidate_id": str(candidate_id)})
    check("Second vote cast attempt rejected", r.status_code == 403)

    print("\n11. Vote tally incremented correctly (exactly once)")
    conn = evm_app.get_db()
    votes = conn.execute("SELECT votes FROM candidates WHERE id = ?", (candidate_id,)).fetchone()["votes"]
    conn.close()
    check("Candidate has exactly 1 vote (not double-counted)", votes == 1)

    print("\n12. Audit log records that a vote was cast, without the candidate choice")
    conn = evm_app.get_db()
    log_row = conn.execute("SELECT * FROM audit_log WHERE voter_id = 'V-1001'").fetchone()
    conn.close()
    check("Audit log has an entry for the voter", log_row is not None)
    check("Audit log row has no candidate/choice column", "candidate" not in log_row.keys())

    print("\n13. Results are sealed while election is open")
    r = client.get("/results")
    check("Results page returns 200 even while sealed", r.status_code == 200)
    check("Results page does not reveal tally while open", b"Full Tally" not in r.data)

    print("\n14. Close election and check results are revealed")
    client.post("/admin/election/close")
    conn = evm_app.get_db()
    check("Election is now closed", evm_app.election_is_open(conn) is False)
    conn.close()
    r = client.get("/results")
    check("Results page now shows the tally", b"Full Tally" in r.data)
    check("Winner (Alice, 1 vote) is shown", b"Alice" in r.data)

    print("\n15. Voting rejected again once election is closed")
    r = client.post("/vote/verify", data={"voter_id": "V-1002"})
    check("Second voter cannot verify after close", r.status_code == 403)

    print(f"\n{'='*40}")
    print(f"  {passed} passed, {failed} failed")
    print(f"{'='*40}\n")

    os.remove(TEST_DB)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
