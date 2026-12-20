import os
import json
from abc import ABC, abstractmethod

# State 1: Platform-Managed Shared Storage (High Risk, Low Setup Cost)
class SharedPlatformStorage:
    def __init__(self, base_dir):
        self.base_dir = base_dir

    def save_backup(self, tenant_id, data):
        # Logical isolation via path separation
        tenant_path = os.path.join(self.base_dir, tenant_id)
        os.makedirs(tenant_path, exist_ok=True)
        file_path = os.path.join(tenant_path, "backup.enc")
        with open(file_path, "w") as f:
            f.write(data)
        return f"[State 1 - Shared] Saved at {file_path} (Logical Isolation)"

# State 2: Platform-Managed Isolated Storage (Logical/Bucket per Tenant)
class IsolatedPlatformStorage:
    def __init__(self, root_dir):
        self.root_dir = root_dir

    def save_backup(self, tenant_id, data):
        # Hard isolation via dedicated tenant buckets/folders
        tenant_bucket = os.path.join(self.root_dir, f"bucket_{tenant_id}")
        os.makedirs(tenant_bucket, exist_ok=True)
        file_path = os.path.join(tenant_bucket, "backup.enc")
        with open(file_path, "w") as f:
            f.write(data)
        return f"[State 2 - Isolated] Saved to dedicated bucket for {tenant_id}"

# State 3: Bring Your Own Storage - BYOS (Customer Ownership, SaaS Credentials)
class BYOSManagedStorage:
    def save_backup(self, tenant_id, tenant_aws_keys, data):
        # SaaS uses tenant-provided IAM credentials to write to tenant's bucket
        print(f"Authenticating using AWS Key {tenant_aws_keys['key_id']} provided by {tenant_id}...")
        return f"[State 3 - BYOS] Backup successfully streamed to {tenant_id}'s external S3 bucket"

# State 4: Direct Client-Side Encryption & Storage (Zero Knowledge)
class ZeroKnowledgeClientStorage:
    def save_backup(self, tenant_id, client_encrypted_data):
        # Platform only acts as blind proxy; cannot decrypt data
        file_path = f"blind_vault/{tenant_id}_ciphertext.bak"
        os.makedirs("blind_vault", exist_ok=True)
        with open(file_path, "w") as f:
            f.write(client_encrypted_data)
        return f"[State 4 - Zero Knowledge] Blind stored ciphertext for {tenant_id} (Unreadable by Platform)"

if __name__ == "__main__":
    print("--- Tenant File Storage: 4 States for Ownership Decisions ---\n")
    
    tenant = "tenant_acme"
    backup_payload = "SECRET_DB_DUMP_2023"

    # 1. Shared Platform Storage
    state1 = SharedPlatformStorage("./platform_shared")
    print(state1.save_backup(tenant, backup_payload))

    # 2. Isolated Platform Storage
    state2 = IsolatedPlatformStorage("./platform_isolated")
    print(state2.save_backup(tenant, backup_payload))

    # 3. Bring Your Own Storage (BYOS)
    state3 = BYOSManagedStorage()
    mock_keys = {"key_id": "AKIA_MOCK_TENANT_KEY", "secret": "MOCK_SECRET"}
    print(state3.save_backup(tenant, mock_keys, backup_payload))

    # 4. Zero-Knowledge Client Storage
    state4 = ZeroKnowledgeClientStorage()
    encrypted_payload = "ENCRYPTED_AES256_BLOB"
    print(state4.save_backup(tenant, encrypted_payload))
    
    print("\nAll 4 ownership decision states executed successfully.")
