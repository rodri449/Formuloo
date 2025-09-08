import ipaddress
import requests
from django.conf import settings

class IPChecker:
    
    def __init__(self):
        # Liste des ranges IP de datacenters connus (exemples)
        self.datacenter_ranges = [
            '198.51.100.0/24',  # Exemple
            '203.0.113.0/24',   # Exemple
        ]
        
        # Liste des VPN connus (simulation)
        self.known_vpn_ips = [
            '192.0.2.1',
            '198.51.100.7',
        ]
    
    def is_datacenter_ip(self, ip):
        """Vérifie si l'IP appartient à un datacenter"""
        try:
            ip_obj = ipaddress.ip_address(ip)
            for range_str in self.datacenter_ranges:
                network = ipaddress.ip_network(range_str)
                if ip_obj in network:
                    return True
            return False
        except Exception:
            return False
    
    def is_vpn_ip(self, ip):
        """Vérifie si l'IP est un VPN connu"""
        return ip in self.known_vpn_ips