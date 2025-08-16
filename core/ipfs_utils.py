"""
MØIRAI IPFS Integration
Handles distributed storage for agent manifests and mesh data
"""

import json
import hashlib
import os
from typing import Dict, Any, Optional, List
from utils.logger import setup_logger

logger = setup_logger(__name__)

class IPFSUtils:
    """IPFS integration utilities for MØIRAI mesh network"""
    
    def __init__(self):
        self.ipfs_client = None
        self.local_cache = {}
        self.mock_mode = True  # Start in mock mode, attempt real IPFS if available
        
        self._check_ipfs_availability()
    
    async def initialize(self):
        """Initialize IPFS client (async version)"""
        self._check_ipfs_availability()
        return not self.mock_mode
    
    async def store_data(self, data: str) -> str:
        """Store data in IPFS and return hash"""
        if self.mock_mode:
            return self._mock_store(data)
        
        try:
            # Real IPFS storage
            result = self.ipfs_client.add_json(data)
            ipfs_hash = result
            logger.info(f"Stored in IPFS: {ipfs_hash}")
            return ipfs_hash
        except Exception as e:
            logger.warning(f"IPFS storage failed, using mock: {e}")
            return self._mock_store(data)
    
    def _mock_store(self, data: str) -> str:
        """Mock IPFS storage using hash"""
        content_hash = hashlib.sha256(data.encode()).hexdigest()
        ipfs_hash = f"Qm{content_hash[:44]}"  # IPFS-like hash format
        self.local_cache[ipfs_hash] = data
        logger.info(f"Mock IPFS storage: {ipfs_hash}")
        return ipfs_hash
    
    def _check_ipfs_availability(self):
        """Check if IPFS client is available"""
        try:
            import ipfshttpclient
            self.ipfs_client = ipfshttpclient.connect()
            
            # Test connection
            version_info = self.ipfs_client.version()
            logger.info(f"IPFS client connected - version: {version_info}")
            self.mock_mode = False
            
        except ImportError:
            logger.info("ipfshttpclient not installed - using local cache mode")
            self.mock_mode = True
        except Exception as e:
            logger.warning(f"IPFS daemon not available: {e} - using local cache mode")
            self.mock_mode = True
    
    def upload_to_ipfs(self, filepath: str) -> Optional[str]:
        """Upload file to IPFS and return hash"""
        try:
            if not os.path.exists(filepath):
                logger.error(f"File not found: {filepath}")
                return None
            
            if self.mock_mode:
                return self._mock_upload(filepath)
            
            # Real IPFS upload
            result = self.ipfs_client.add(filepath)
            ipfs_hash = result['Hash']
            
            logger.info(f"Uploaded to IPFS - Hash: {ipfs_hash}")
            
            # Cache locally as well
            with open(filepath, 'rb') as f:
                content = f.read()
                self.local_cache[ipfs_hash] = content
            
            return ipfs_hash
            
        except Exception as e:
            logger.error(f"IPFS upload failed: {e}")
            # Fallback to mock upload
            return self._mock_upload(filepath)
    
    def _mock_upload(self, filepath: str) -> str:
        """Mock IPFS upload using local cache"""
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            
            # Generate deterministic hash
            hash_obj = hashlib.sha256(content)
            mock_hash = f"Qm{hash_obj.hexdigest()[:44]}"  # IPFS-like hash format
            
            # Store in local cache
            self.local_cache[mock_hash] = content
            
            logger.info(f"Mock IPFS upload - Hash: {mock_hash} (cached locally)")
            return mock_hash
            
        except Exception as e:
            logger.error(f"Mock upload failed: {e}")
            return None
    
    def upload_agent_manifest(self, agent_data: Dict[str, Any]) -> Optional[str]:
        """Upload agent manifest to IPFS"""
        try:
            # Create temporary file for agent manifest
            manifest_file = f"/tmp/agent_manifest_{agent_data.get('agent_type', 'unknown')}.json"
            
            with open(manifest_file, 'w') as f:
                json.dump(agent_data, f, indent=2)
            
            ipfs_hash = self.upload_to_ipfs(manifest_file)
            
            # Cleanup temporary file
            try:
                os.remove(manifest_file)
            except:
                pass
            
            if ipfs_hash:
                logger.info(f"Agent manifest uploaded - Hash: {ipfs_hash}")
            
            return ipfs_hash
            
        except Exception as e:
            logger.error(f"Agent manifest upload failed: {e}")
            return None
    
    def retrieve_from_ipfs(self, ipfs_hash: str) -> Optional[bytes]:
        """Retrieve content from IPFS by hash"""
        try:
            # Check local cache first
            if ipfs_hash in self.local_cache:
                logger.info(f"Retrieved from local cache: {ipfs_hash}")
                return self.local_cache[ipfs_hash]
            
            if self.mock_mode:
                logger.warning(f"Content not found in local cache: {ipfs_hash}")
                return None
            
            # Real IPFS retrieval
            content = self.ipfs_client.cat(ipfs_hash)
            
            # Cache for future use
            self.local_cache[ipfs_hash] = content
            
            logger.info(f"Retrieved from IPFS: {ipfs_hash}")
            return content
            
        except Exception as e:
            logger.error(f"IPFS retrieval failed for {ipfs_hash}: {e}")
            return None
    
    def pin_content(self, ipfs_hash: str) -> bool:
        """Pin content to prevent garbage collection"""
        try:
            if self.mock_mode:
                logger.info(f"Mock pinning: {ipfs_hash} (already cached)")
                return ipfs_hash in self.local_cache
            
            self.ipfs_client.pin.add(ipfs_hash)
            logger.info(f"Pinned content: {ipfs_hash}")
            return True
            
        except Exception as e:
            logger.error(f"Pin failed for {ipfs_hash}: {e}")
            return False
    
    def get_network_stats(self) -> Dict[str, Any]:
        """Get IPFS network statistics"""
        try:
            if self.mock_mode:
                return {
                    'mode': 'local_cache',
                    'cached_items': len(self.local_cache),
                    'cache_size_bytes': sum(len(content) for content in self.local_cache.values()),
                    'ipfs_daemon': 'not_available'
                }
            
            # Real IPFS stats
            stats = self.ipfs_client.stats.bw()
            repo_stats = self.ipfs_client.stats.repo()
            
            return {
                'mode': 'ipfs_network',
                'bandwidth': stats,
                'repository': repo_stats,
                'cached_items': len(self.local_cache),
                'ipfs_daemon': 'connected'
            }
            
        except Exception as e:
            logger.error(f"Failed to get IPFS stats: {e}")
            return {'error': str(e)}
    
    def list_cached_content(self) -> List[Dict[str, Any]]:
        """List all cached content hashes"""
        return [
            {
                'hash': hash_val,
                'size_bytes': len(content),
                'type': 'cached'
            }
            for hash_val, content in self.local_cache.items()
        ]

# Global instance
ipfs_utils = IPFSUtils()

# Convenience functions
def upload_to_ipfs(filepath: str) -> Optional[str]:
    """Upload file to IPFS - convenience function"""
    return ipfs_utils.upload_to_ipfs(filepath)

def upload_agent_manifest(agent_data: Dict[str, Any]) -> Optional[str]:
    """Upload agent manifest - convenience function"""
    return ipfs_utils.upload_agent_manifest(agent_data)

def retrieve_from_ipfs(ipfs_hash: str) -> Optional[bytes]:
    """Retrieve from IPFS - convenience function"""
    return ipfs_utils.retrieve_from_ipfs(ipfs_hash)

def get_ipfs_stats() -> Dict[str, Any]:
    """Get IPFS stats - convenience function"""
    return ipfs_utils.get_network_stats()