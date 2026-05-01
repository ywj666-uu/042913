from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import hashlib
import json
import uuid
import sys
import os


class TokenType(Enum):
    CCXP = "CCXP"
    NFT = "NFT"
    GOVERNANCE = "GOVERNANCE"


class TransactionStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"


@dataclass
class Wallet:
    address: str
    private_key: str
    public_key: str
    owner: str
    balance: Dict[str, float] = field(default_factory=dict)
    nfts: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    nonce: int = 0


@dataclass
class Transaction:
    tx_hash: str
    from_address: str
    to_address: str
    value: float
    token_type: str
    gas_fee: float
    status: TransactionStatus
    timestamp: str
    block_number: int
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Block:
    block_number: int
    timestamp: str
    previous_hash: str
    transactions: List[str]
    merkle_root: str
    validator: str
    nonce: int
    hash: str = ""


@dataclass
class CarbonCredit:
    id: str
    owner_address: str
    amount: float
    source_type: str
    verification_status: str
    created_at: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EcoNFT:
    token_id: str
    name: str
    description: str
    image_uri: str
    owner_address: str
    rarity: str
    attributes: Dict[str, Any]
    minted_at: str
    mint_tx_hash: str
    transfer_history: List[Dict[str, Any]] = field(default_factory=list)


class PolygonTokenSystem:
    CCXP_TOKEN_NAME = "CarbonCreditX Protocol"
    CCXP_TOKEN_SYMBOL = "CCXP"
    CCXP_DECIMALS = 18
    CCXP_TOTAL_SUPPLY = 1000000000
    
    GAS_FEE_BASE = 0.0001
    BLOCK_TIME_SECONDS = 2
    
    VERIFICATION_THRESHOLD = 0.8
    
    RARITY_LEVELS = {
        "common": {"weight": 0.60, "emission": 10},
        "uncommon": {"weight": 0.25, "emission": 25},
        "rare": {"weight": 0.10, "emission": 50},
        "epic": {"weight": 0.04, "emission": 100},
        "legendary": {"weight": 0.01, "emission": 250},
    }
    
    ACHIEVEMENT_TYPES = {
        "wind_warrior": {
            "name": "风语战士",
            "description": "参与10次防风固沙活动",
            "criteria": {"type": "wind_planting", "count": 10},
            "rarity": "uncommon",
        },
        "dust_defender": {
            "name": "扬尘守护者",
            "description": "参与20次防尘物资配送",
            "criteria": {"type": "dust_delivery", "count": 20},
            "rarity": "uncommon",
        },
        "elderly_angel": {
            "name": "夕阳天使",
            "description": "完成50次独居老人探访",
            "criteria": {"type": "elderly_check", "count": 50},
            "rarity": "rare",
        },
        "community_hero": {
            "name": "社区英雄",
            "description": "完成100次各类互助行动",
            "criteria": {"type": "total_actions", "count": 100},
            "rarity": "epic",
        },
        "carbon_master": {
            "name": "碳汇大师",
            "description": "累计贡献1000单位碳吸收",
            "criteria": {"type": "carbon_contribution", "count": 1000},
            "rarity": "legendary",
        },
        "weather_resilient": {
            "name": "气候韧性者",
            "description": "经历并应对50次极端天气事件",
            "criteria": {"type": "extreme_weather", "count": 50},
            "rarity": "rare",
        },
    }
    
    def __init__(
        self,
        chain_name: str = "CommunityChain",
        use_simulation: bool = True,
    ):
        self.chain_name = chain_name
        self.use_simulation = use_simulation
        
        self.wallets: Dict[str, Wallet] = {}
        self.transactions: Dict[str, Transaction] = {}
        self.blocks: List[Block] = []
        self.carbon_credits: Dict[str, CarbonCredit] = {}
        self.nfts: Dict[str, EcoNFT] = {}
        
        self.contract_addresses: Dict[str, str] = {}
        
        self.ccxp_supply = self.CCXP_TOTAL_SUPPLY
        self.ccxp_circulating = 0
        
        self.block_number = 0
        self.pending_transactions: List[str] = []
        
        self.user_activities: Dict[str, Dict[str, int]] = {}
        self.user_carbon_contributions: Dict[str, float] = {}
        
        self._initialize_genesis_block()
        self._deploy_contracts()
    
    def _generate_hash(self, data: str) -> str:
        return hashlib.sha256(data.encode()).hexdigest()
    
    def _generate_address(self) -> str:
        return "0x" + self._generate_hash(str(uuid.uuid4()))[:40]
    
    def _initialize_genesis_block(self):
        genesis_block = Block(
            block_number=0,
            timestamp=datetime.now().isoformat(),
            previous_hash="0x0000000000000000000000000000000000000000000000000000000000000000",
            transactions=[],
            merkle_root="0x0000000000000000000000000000000000000000000000000000000000000000",
            validator="genesis",
            nonce=0,
        )
        genesis_block.hash = self._generate_hash(json.dumps({
            "number": genesis_block.block_number,
            "timestamp": genesis_block.timestamp,
            "previous": genesis_block.previous_hash,
            "transactions": genesis_block.transactions,
        }, sort_keys=True))
        
        self.blocks.append(genesis_block)
        self.block_number = 1
    
    def _deploy_contracts(self):
        self.contract_addresses["CCXP"] = self._generate_address()
        self.contract_addresses["CarbonNFT"] = self._generate_address()
        self.contract_addresses["Governance"] = self._generate_address()
        self.contract_addresses["CarbonCredit"] = self._generate_address()
        
        treasury_address = self._generate_address()
        treasury_wallet = Wallet(
            address=treasury_address,
            private_key=self._generate_hash("treasury" + str(uuid.uuid4())),
            public_key=self._generate_hash("treasury_public" + str(uuid.uuid4())),
            owner="Treasury",
            balance={"CCXP": self.CCXP_TOTAL_SUPPLY},
        )
        self.wallets[treasury_address] = treasury_wallet
        self.contract_addresses["Treasury"] = treasury_address
    
    def create_wallet(self, owner: str, initial_ccxp: float = 0.0) -> Dict[str, Any]:
        private_key = self._generate_hash(str(uuid.uuid4()) + owner)
        public_key = self._generate_hash(private_key + "public")
        address = self._generate_address()
        
        wallet = Wallet(
            address=address,
            private_key=private_key,
            public_key=public_key,
            owner=owner,
            balance={"CCXP": initial_ccxp},
        )
        
        if initial_ccxp > 0:
            treasury = self.wallets.get(self.contract_addresses.get("Treasury"))
            if treasury and treasury.balance.get("CCXP", 0) >= initial_ccxp:
                treasury.balance["CCXP"] -= initial_ccxp
                self.ccxp_circulating += initial_ccxp
        
        self.wallets[address] = wallet
        self.user_activities[address] = {
            "wind_planting": 0,
            "dust_delivery": 0,
            "elderly_check": 0,
            "total_actions": 0,
            "extreme_weather": 0,
        }
        self.user_carbon_contributions[address] = 0.0
        
        return {
            "success": True,
            "address": address,
            "owner": owner,
            "public_key": public_key,
            "initial_balance": initial_ccxp,
            "created_at": wallet.created_at,
        }
    
    def _create_transaction(
        self,
        from_address: str,
        to_address: str,
        value: float,
        token_type: str,
        metadata: Dict[str, Any] = None,
    ) -> Optional[Transaction]:
        from_wallet = self.wallets.get(from_address)
        if not from_wallet:
            return None
        
        if token_type == "CCXP":
            if from_wallet.balance.get("CCXP", 0) < value:
                return None
        
        gas_fee = self.GAS_FEE_BASE * (1 + random.random())
        
        tx_data = {
            "from": from_address,
            "to": to_address,
            "value": value,
            "token_type": token_type,
            "gas_fee": gas_fee,
            "timestamp": datetime.now().isoformat(),
            "nonce": from_wallet.nonce,
        }
        
        tx_hash = "0x" + self._generate_hash(json.dumps(tx_data, sort_keys=True))
        
        transaction = Transaction(
            tx_hash=tx_hash,
            from_address=from_address,
            to_address=to_address,
            value=value,
            token_type=token_type,
            gas_fee=gas_fee,
            status=TransactionStatus.PENDING,
            timestamp=datetime.now().isoformat(),
            block_number=-1,
            metadata=metadata or {},
        )
        
        self.transactions[tx_hash] = transaction
        self.pending_transactions.append(tx_hash)
        
        from_wallet.nonce += 1
        
        return transaction
    
    def _mine_block(self) -> Optional[Block]:
        if not self.pending_transactions:
            return None
        
        transactions_to_mine = self.pending_transactions[:min(100, len(self.pending_transactions))]
        
        merkle_data = "".join(sorted(transactions_to_mine))
        merkle_root = "0x" + self._generate_hash(merkle_data)
        
        previous_block = self.blocks[-1]
        
        block = Block(
            block_number=self.block_number,
            timestamp=datetime.now().isoformat(),
            previous_hash=previous_block.hash,
            transactions=transactions_to_mine,
            merkle_root=merkle_root,
            validator=self._generate_address(),
            nonce=random.randint(0, 1000000),
        )
        
        block.hash = "0x" + self._generate_hash(json.dumps({
            "number": block.block_number,
            "timestamp": block.timestamp,
            "previous": block.previous_hash,
            "merkle_root": block.merkle_root,
            "transactions": block.transactions,
            "validator": block.validator,
            "nonce": block.nonce,
        }, sort_keys=True))
        
        for tx_hash in transactions_to_mine:
            tx = self.transactions.get(tx_hash)
            if tx:
                tx.status = TransactionStatus.CONFIRMED
                tx.block_number = self.block_number
                
                if tx.token_type == "CCXP":
                    from_wallet = self.wallets.get(tx.from_address)
                    to_wallet = self.wallets.get(tx.to_address)
                    
                    if from_wallet and to_wallet:
                        from_wallet.balance["CCXP"] -= tx.value
                        to_wallet.balance["CCXP"] = to_wallet.balance.get("CCXP", 0) + tx.value
        
        self.blocks.append(block)
        self.block_number += 1
        self.pending_transactions = [
            tx for tx in self.pending_transactions
            if tx not in transactions_to_mine
        ]
        
        return block
    
    def transfer_ccxp(
        self,
        from_address: str,
        to_address: str,
        amount: float,
        reason: str = "transfer",
    ) -> Dict[str, Any]:
        if amount <= 0:
            return {"success": False, "error": "Invalid amount"}
        
        from_wallet = self.wallets.get(from_address)
        to_wallet = self.wallets.get(to_address)
        
        if not from_wallet:
            return {"success": False, "error": "Sender wallet not found"}
        if not to_wallet:
            return {"success": False, "error": "Receiver wallet not found"}
        
        if from_wallet.balance.get("CCXP", 0) < amount:
            return {"success": False, "error": "Insufficient balance"}
        
        transaction = self._create_transaction(
            from_address=from_address,
            to_address=to_address,
            value=amount,
            token_type="CCXP",
            metadata={"reason": reason},
        )
        
        if transaction:
            self._mine_block()
            
            return {
                "success": True,
                "tx_hash": transaction.tx_hash,
                "from": from_address,
                "to": to_address,
                "amount": amount,
                "gas_fee": transaction.gas_fee,
                "status": transaction.status.value,
                "block_number": transaction.block_number,
            }
        
        return {"success": False, "error": "Transaction creation failed"}
    
    def mint_carbon_credit(
        self,
        owner_address: str,
        amount: float,
        source_type: str,
        metadata: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        credit_id = "CC-" + self._generate_hash(str(uuid.uuid4()))[:16]
        
        credit = CarbonCredit(
            id=credit_id,
            owner_address=owner_address,
            amount=amount,
            source_type=source_type,
            verification_status="verified" if random.random() < self.VERIFICATION_THRESHOLD else "pending",
            created_at=datetime.now().isoformat(),
            metadata=metadata or {},
        )
        
        self.carbon_credits[credit_id] = credit
        
        ccxp_reward = amount * 1.0
        treasury = self.wallets.get(self.contract_addresses.get("Treasury"))
        owner_wallet = self.wallets.get(owner_address)
        
        if treasury and owner_wallet:
            if treasury.balance.get("CCXP", 0) >= ccxp_reward:
                owner_wallet.balance["CCXP"] = owner_wallet.balance.get("CCXP", 0) + ccxp_reward
                treasury.balance["CCXP"] -= ccxp_reward
                self.ccxp_circulating += ccxp_reward
        
        if owner_address in self.user_activities:
            if source_type in ["wind_planting", "tree_planting"]:
                self.user_activities[owner_address]["wind_planting"] += 1
            self.user_activities[owner_address]["total_actions"] += 1
        
        if owner_address in self.user_carbon_contributions:
            self.user_carbon_contributions[owner_address] += amount
        
        return {
            "success": True,
            "credit_id": credit_id,
            "amount": amount,
            "ccxp_reward": ccxp_reward,
            "source_type": source_type,
            "verification_status": credit.verification_status,
            "created_at": credit.created_at,
        }
    
    def _determine_rarity(self) -> str:
        rand = random.random()
        cumulative = 0.0
        
        for rarity, info in self.RARITY_LEVELS.items():
            cumulative += info["weight"]
            if rand <= cumulative:
                return rarity
        
        return "common"
    
    def mint_achievement_nft(
        self,
        user_address: str,
        achievement_type: str,
    ) -> Dict[str, Any]:
        if achievement_type not in self.ACHIEVEMENT_TYPES:
            return {"success": False, "error": f"Unknown achievement type: {achievement_type}"}
        
        achievement = self.ACHIEVEMENT_TYPES[achievement_type]
        criteria = achievement["criteria"]
        
        activities = self.user_activities.get(user_address, {})
        actual_count = activities.get(criteria["type"], 0)
        
        if criteria["type"] == "carbon_contribution":
            actual_count = self.user_carbon_contributions.get(user_address, 0)
        
        if actual_count < criteria["count"]:
            return {
                "success": False,
                "error": f"Criteria not met. Need {criteria['count']}, have {actual_count}",
                "progress": actual_count,
                "required": criteria["count"],
            }
        
        token_id = "NFT-" + self._generate_hash(str(uuid.uuid4()))[:12]
        
        rarity = achievement["rarity"]
        
        nft = EcoNFT(
            token_id=token_id,
            name=achievement["name"],
            description=achievement["description"],
            image_uri=f"ipfs://nft/{token_id}.png",
            owner_address=user_address,
            rarity=rarity,
            attributes={
                "achievement_type": achievement_type,
                "criteria_count": criteria["count"],
                "actual_count": actual_count,
                "emission_value": self.RARITY_LEVELS[rarity]["emission"],
            },
            minted_at=datetime.now().isoformat(),
            mint_tx_hash="",
        )
        
        mint_tx = self._create_transaction(
            from_address=self.contract_addresses.get("CarbonNFT", "0x0"),
            to_address=user_address,
            value=0,
            token_type="NFT",
            metadata={"token_id": token_id, "nft_data": nft.__dict__},
        )
        
        if mint_tx:
            nft.mint_tx_hash = mint_tx.tx_hash
            self._mine_block()
        
        self.nfts[token_id] = nft
        
        user_wallet = self.wallets.get(user_address)
        if user_wallet and token_id not in user_wallet.nfts:
            user_wallet.nfts.append(token_id)
        
        ccxp_bonus = self.RARITY_LEVELS[rarity]["emission"]
        treasury = self.wallets.get(self.contract_addresses.get("Treasury"))
        
        if treasury and user_wallet:
            if treasury.balance.get("CCXP", 0) >= ccxp_bonus:
                user_wallet.balance["CCXP"] = user_wallet.balance.get("CCXP", 0) + ccxp_bonus
                treasury.balance["CCXP"] -= ccxp_bonus
                self.ccxp_circulating += ccxp_bonus
        
        return {
            "success": True,
            "token_id": token_id,
            "name": nft.name,
            "description": nft.description,
            "rarity": rarity,
            "emission_value": self.RARITY_LEVELS[rarity]["emission"],
            "ccxp_bonus": ccxp_bonus,
            "minted_at": nft.minted_at,
            "tx_hash": nft.mint_tx_hash,
            "attributes": nft.attributes,
        }
    
    def record_activity(
        self,
        user_address: str,
        activity_type: str,
        carbon_contribution: float = 0.0,
        metadata: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        if user_address not in self.user_activities:
            self.user_activities[user_address] = {
                "wind_planting": 0,
                "dust_delivery": 0,
                "elderly_check": 0,
                "total_actions": 0,
                "extreme_weather": 0,
            }
        
        if activity_type in self.user_activities[user_address]:
            self.user_activities[user_address][activity_type] += 1
        self.user_activities[user_address]["total_actions"] += 1
        
        if carbon_contribution > 0 and user_address in self.user_carbon_contributions:
            self.user_carbon_contributions[user_address] += carbon_contribution
        
        achievements_earned = []
        for ach_type, ach_info in self.ACHIEVEMENT_TYPES.items():
            criteria = ach_info["criteria"]
            actual_count = 0
            
            if criteria["type"] == "carbon_contribution":
                actual_count = self.user_carbon_contributions.get(user_address, 0)
            else:
                actual_count = self.user_activities[user_address].get(criteria["type"], 0)
            
            if actual_count == criteria["count"]:
                nft_result = self.mint_achievement_nft(user_address, ach_type)
                if nft_result.get("success"):
                    achievements_earned.append(nft_result)
        
        return {
            "success": True,
            "activity_type": activity_type,
            "new_activity_count": self.user_activities[user_address].get(activity_type, 0),
            "total_actions": self.user_activities[user_address].get("total_actions", 0),
            "carbon_contribution_added": carbon_contribution,
            "achievements_earned": achievements_earned,
        }
    
    def get_wallet_info(self, address: str) -> Dict[str, Any]:
        wallet = self.wallets.get(address)
        if not wallet:
            return {"success": False, "error": "Wallet not found"}
        
        user_nfts = []
        for nft_id in wallet.nfts:
            nft = self.nfts.get(nft_id)
            if nft:
                user_nfts.append({
                    "token_id": nft.token_id,
                    "name": nft.name,
                    "rarity": nft.rarity,
                    "emission_value": self.RARITY_LEVELS[nft.rarity]["emission"],
                    "attributes": nft.attributes,
                    "minted_at": nft.minted_at,
                })
        
        return {
            "success": True,
            "address": wallet.address,
            "owner": wallet.owner,
            "balance": wallet.balance.copy(),
            "nfts": user_nfts,
            "nft_count": len(user_nfts),
            "activities": self.user_activities.get(address, {}),
            "carbon_contributions": self.user_carbon_contributions.get(address, 0.0),
            "created_at": wallet.created_at,
        }
    
    def get_chain_info(self) -> Dict[str, Any]:
        latest_block = self.blocks[-1] if self.blocks else None
        
        return {
            "chain_name": self.chain_name,
            "network_type": "Simulation (Polygon-compatible)",
            "block_height": self.block_number - 1,
            "latest_block": {
                "number": latest_block.block_number if latest_block else 0,
                "hash": latest_block.hash if latest_block else None,
                "timestamp": latest_block.timestamp if latest_block else None,
                "transaction_count": len(latest_block.transactions) if latest_block else 0,
            } if latest_block else None,
            "token_info": {
                "CCXP": {
                    "name": self.CCXP_TOKEN_NAME,
                    "symbol": self.CCXP_TOKEN_SYMBOL,
                    "decimals": self.CCXP_DECIMALS,
                    "total_supply": self.CCXP_TOTAL_SUPPLY,
                    "circulating_supply": self.ccxp_circulating,
                }
            },
            "contracts": self.contract_addresses,
            "statistics": {
                "total_wallets": len(self.wallets),
                "total_transactions": len(self.transactions),
                "total_blocks": len(self.blocks),
                "total_nfts": len(self.nfts),
                "total_carbon_credits": len(self.carbon_credits),
                "pending_transactions": len(self.pending_transactions),
            },
            "nft_achievement_system": {
                "description": "防风固沙行为可铸造成NFT成就与碳积分",
                "available_achievements": [
                    {
                        "type": k,
                        "name": v["name"],
                        "description": v["description"],
                        "rarity": v["rarity"],
                        "emission_value": self.RARITY_LEVELS[v["rarity"]]["emission"],
                    }
                    for k, v in self.ACHIEVEMENT_TYPES.items()
                ],
            },
            "carbon_tokenomics": {
                "description": "社区碳汇通证体系",
                "features": [
                    "碳汇行为铸造CCXP代币",
                    "成就解锁NFT奖励",
                    "DAO治理投票权",
                    "应急物资兑换",
                    "社区声望系统",
                ],
            },
        }
