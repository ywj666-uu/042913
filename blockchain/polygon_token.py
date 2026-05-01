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
    
    SPRING_REFORESTATION_START = (5, 1)
    SPRING_REFORESTATION_END = (5, 15)
    SPRING_REFORESTATION_MULTIPLIER = 1.5
    
    CHANGCHUN_LATITUDE_RANGE = (43.5, 44.5)
    CHANGCHUN_LONGITUDE_RANGE = (125.0, 126.0)
    
    TREE_PLANTING_TYPES = [
        "wind_planting",
        "tree_planting",
        "forest_restoration",
        "windbreak_planting",
        "sand_fixation_planting",
        "spring_planting",
        "reforestation",
    ]
    
    SEMANTIC_MAPPING = {
        "劳动": "labor_related",
        "worker": "labor_related",
        "labour": "labor_related",
        "五一": "may_day",
        "may_day": "may_day",
        "植树节": "arbor_day",
        "arbor_day": "arbor_day",
        "植树": "tree_planting_activity",
        "planting": "tree_planting_activity",
        "清理": "labor_related",
        "clean": "labor_related",
        "搬运": "labor_related",
        "carry": "labor_related",
        "transport": "labor_related",
        "修缮": "labor_related",
        "repair": "labor_related",
        "维护": "labor_related",
        "maintain": "labor_related",
        "清洁": "labor_related",
        "清扫": "labor_related",
        "sweep": "labor_related",
        "整理": "labor_related",
        "organize": "labor_related",
        "配送": "labor_related",
        "deliver": "labor_related",
        "物资": "labor_related",
        "supply": "labor_related",
        "帮扶": "labor_related",
        "help": "labor_related",
        "志愿服务": "labor_related",
        "volunteer": "labor_related",
        "建设": "labor_related",
        "build": "labor_related",
        "服务": "labor_related",
        "service": "labor_related",
        "环保": "labor_related",
        "environment": "labor_related",
    }
    
    LABOR_ACHIEVEMENT_CRITERIA = {
        "type": "labor_actions",
        "count": 5,
    }
    
    ADVERSITY_WEIGHT_CONFIG = {
        "high_wind_multiplier": 1.3,
        "low_temp_multiplier": 1.2,
        "high_aqi_multiplier": 1.15,
        "combined_adversity_multiplier": 1.5,
        "low_temp_threshold_celsius": 5,
        "high_aqi_threshold": 100,
        "high_wind_threshold_level": 5,
    }
    
    GENERAL_LABOR_TRIGGERS = [
        "劳动", "worker", "labour", "五一", "may_day",
        "清理", "clean", "搬运", "carry", "transport",
        "修缮", "repair", "维护", "maintain",
        "清洁", "清扫", "sweep", "整理", "organize",
        "配送", "deliver", "物资", "supply",
        "帮扶", "help", "志愿服务", "volunteer",
        "建设", "build", "服务", "service",
        "环保", "environment", "植树", "planting",
    ]
    
    ACHIEVEMENT_TYPES = {
        "wind_warrior": {
            "name": "风语战士",
            "description": "参与10次防风固沙活动",
            "criteria": {"type": "wind_planting", "count": 10},
            "rarity": "uncommon",
            "seasonal": False,
        },
        "dust_defender": {
            "name": "扬尘守护者",
            "description": "参与20次防尘物资配送",
            "criteria": {"type": "dust_delivery", "count": 20},
            "rarity": "uncommon",
            "seasonal": False,
        },
        "elderly_angel": {
            "name": "夕阳天使",
            "description": "完成50次独居老人探访",
            "criteria": {"type": "elderly_check", "count": 50},
            "rarity": "rare",
            "seasonal": False,
        },
        "community_hero": {
            "name": "社区英雄",
            "description": "完成100次各类互助行动",
            "criteria": {"type": "total_actions", "count": 100},
            "rarity": "epic",
            "seasonal": False,
        },
        "carbon_master": {
            "name": "碳汇大师",
            "description": "累计贡献1000单位碳吸收",
            "criteria": {"type": "carbon_contribution", "count": 1000},
            "rarity": "legendary",
            "seasonal": False,
        },
        "weather_resilient": {
            "name": "气候韧性者",
            "description": "经历并应对50次极端天气事件",
            "criteria": {"type": "extreme_weather", "count": 50},
            "rarity": "rare",
            "seasonal": False,
        },
        "labor_star": {
            "name": "劳动之星",
            "description": "五一劳动节限定：完成5次社区劳动活动",
            "criteria": {"type": "labor_actions", "count": 5},
            "rarity": "rare",
            "seasonal": True,
            "season": "may_day",
            "semantic_triggers": "GENERAL_LABOR_TRIGGERS",
        },
        "spring_planter": {
            "name": "春造先锋",
            "description": "春季造林限定：参与5次春季植树活动",
            "criteria": {"type": "spring_planting_actions", "count": 5},
            "rarity": "rare",
            "seasonal": True,
            "season": "spring_reforestation",
            "semantic_triggers": ["植树", "planting", "春造", "spring", "造林", "reforest", "防风", "固沙"],
        },
        "may_day_hero": {
            "name": "五一英雄",
            "description": "五一限定：完成10次互助劳动",
            "criteria": {"type": "labor_actions", "count": 10},
            "rarity": "epic",
            "seasonal": True,
            "season": "may_day",
            "semantic_triggers": "GENERAL_LABOR_TRIGGERS",
        },
    }
    
    def __init__(
        self,
        chain_name: str = "CommunityChain",
        use_simulation: bool = True,
        community_lat: float = None,
        community_lon: float = None,
    ):
        self.chain_name = chain_name
        self.use_simulation = use_simulation
        
        self.community_lat = community_lat
        self.community_lon = community_lon
        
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
    
    def _is_changchun_location(self) -> bool:
        if self.community_lat is None or self.community_lon is None:
            return "changchun" in self.chain_name.lower()
        
        lat_in_range = (
            self.CHANGCHUN_LATITUDE_RANGE[0] <= self.community_lat <= self.CHANGCHUN_LATITUDE_RANGE[1]
        )
        lon_in_range = (
            self.CHANGCHUN_LONGITUDE_RANGE[0] <= self.community_lon <= self.CHANGCHUN_LONGITUDE_RANGE[1]
        )
        
        return lat_in_range and lon_in_range
    
    def _is_spring_reforestation_period(self, check_date: datetime = None) -> bool:
        if check_date is None:
            check_date = datetime.now()
        
        month = check_date.month
        day = check_date.day
        
        start_month, start_day = self.SPRING_REFORESTATION_START
        end_month, end_day = self.SPRING_REFORESTATION_END
        
        if month == start_month and day >= start_day:
            return True
        if month == end_month and day <= end_day:
            return True
        if start_month < month < end_month:
            return True
        
        return False
    
    def _is_tree_planting_activity(self, activity_type: str, source_type: str = None) -> bool:
        activity_lower = activity_type.lower()
        
        if activity_lower in [t.lower() for t in self.TREE_PLANTING_TYPES]:
            return True
        
        if source_type and source_type.lower() in [t.lower() for t in self.TREE_PLANTING_TYPES]:
            return True
        
        for trigger in ["plant", "tree", "造林", "植树", "防风", "固沙", "reforest"]:
            if trigger in activity_lower:
                return True
        
        return False
    
    def _semantic_match_for_labor(self, activity_type: str, metadata: Dict[str, Any] = None) -> bool:
        activity_lower = activity_type.lower()
        
        for trigger, category in self.SEMANTIC_MAPPING.items():
            if category in ["labor_related", "may_day", "tree_planting_activity"] and trigger.lower() in activity_lower:
                return True
        
        if metadata:
            desc = metadata.get("description", "")
            action_type = metadata.get("action_type", "")
            
            for trigger in self.GENERAL_LABOR_TRIGGERS:
                if trigger.lower() in desc.lower() or trigger.lower() in action_type.lower():
                    return True
        
        return False
    
    def _get_adversity_factors(
        self,
        metadata: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        adversity_factors = {
            "is_high_wind": False,
            "is_low_temp": False,
            "is_high_aqi": False,
            "wind_level": 0,
            "temperature": None,
            "aqi": 0,
            "adversity_count": 0,
            "adversity_multiplier": 1.0,
            "adversity_types": [],
        }
        
        if not metadata:
            return adversity_factors
        
        env_data = metadata.get("environment", {}) or metadata.get("weather_data", {}) or {}
        
        is_high_wind = metadata.get("is_high_wind", env_data.get("is_high_wind", False))
        wind_level = metadata.get("wind_level", env_data.get("wind_level", 0))
        
        if is_high_wind or wind_level >= self.ADVERSITY_WEIGHT_CONFIG["high_wind_threshold_level"]:
            adversity_factors["is_high_wind"] = True
            adversity_factors["wind_level"] = wind_level if wind_level else self.ADVERSITY_WEIGHT_CONFIG["high_wind_threshold_level"]
            adversity_factors["adversity_count"] += 1
            adversity_factors["adversity_types"].append("high_wind")
        
        temperature = metadata.get("temperature", env_data.get("temperature", None))
        if temperature is not None and temperature <= self.ADVERSITY_WEIGHT_CONFIG["low_temp_threshold_celsius"]:
            adversity_factors["is_low_temp"] = True
            adversity_factors["temperature"] = temperature
            adversity_factors["adversity_count"] += 1
            adversity_factors["adversity_types"].append("low_temp")
        
        aqi = metadata.get("aqi", env_data.get("aqi", 0))
        if aqi >= self.ADVERSITY_WEIGHT_CONFIG["high_aqi_threshold"]:
            adversity_factors["is_high_aqi"] = True
            adversity_factors["aqi"] = aqi
            adversity_factors["adversity_count"] += 1
            adversity_factors["adversity_types"].append("high_aqi")
        
        if adversity_factors["adversity_count"] >= 2:
            adversity_factors["adversity_multiplier"] = self.ADVERSITY_WEIGHT_CONFIG["combined_adversity_multiplier"]
        elif adversity_factors["is_high_wind"]:
            adversity_factors["adversity_multiplier"] = self.ADVERSITY_WEIGHT_CONFIG["high_wind_multiplier"]
        elif adversity_factors["is_low_temp"]:
            adversity_factors["adversity_multiplier"] = self.ADVERSITY_WEIGHT_CONFIG["low_temp_multiplier"]
        elif adversity_factors["is_high_aqi"]:
            adversity_factors["adversity_multiplier"] = self.ADVERSITY_WEIGHT_CONFIG["high_aqi_multiplier"]
        
        return adversity_factors
    
    def _get_spacetime_multiplier(
        self,
        activity_type: str,
        source_type: str = None,
        metadata: Dict[str, Any] = None,
    ) -> Tuple[float, Dict[str, Any]]:
        multiplier = 1.0
        factors = {
            "location_match": False,
            "time_match": False,
            "activity_match": False,
            "spring_reforestation_active": False,
            "spring_reforestation_multiplier": 1.0,
        }
        
        is_changchun = self._is_changchun_location()
        is_spring_period = self._is_spring_reforestation_period()
        is_tree_activity = self._is_tree_planting_activity(activity_type, source_type)
        is_labor_activity = self._semantic_match_for_labor(activity_type, metadata)
        
        factors["location_match"] = is_changchun
        factors["time_match"] = is_spring_period
        factors["activity_match"] = is_tree_activity
        factors["is_labor_activity"] = is_labor_activity
        
        if is_changchun and is_spring_period and is_tree_activity:
            spring_multiplier = self.SPRING_REFORESTATION_MULTIPLIER
            factors["spring_reforestation_active"] = True
            factors["spring_reforestation_multiplier"] = spring_multiplier
            multiplier *= spring_multiplier
        
        adversity_factors = self._get_adversity_factors(metadata)
        factors["adversity"] = adversity_factors
        
        activity_lower = activity_type.lower()
        is_indoor_activity = (
            "indoor" in activity_lower or 
            "室内" in activity_type
        )
        
        if is_tree_activity:
            is_outdoor_activity = True
        elif is_labor_activity:
            is_outdoor_activity = not is_indoor_activity
        else:
            is_outdoor_activity = False
        
        factors["is_indoor_activity"] = is_indoor_activity
        factors["is_outdoor_activity"] = is_outdoor_activity
        
        if is_outdoor_activity and adversity_factors["adversity_count"] > 0:
            multiplier *= adversity_factors["adversity_multiplier"]
            factors["adversity_weight_applied"] = True
        else:
            factors["adversity_weight_applied"] = False
        
        factors["final_multiplier"] = multiplier
        
        return multiplier, factors
    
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
            "labor_actions": 0,
            "spring_planting_actions": 0,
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
        multiplier, spacetime_factors = self._get_spacetime_multiplier(
            activity_type=source_type,
            source_type=source_type,
            metadata=metadata,
        )
        
        adjusted_amount = amount * multiplier
        
        credit_id = "CC-" + self._generate_hash(str(uuid.uuid4()))[:16]
        
        credit_metadata = metadata or {}
        credit_metadata["spacetime_multiplier"] = multiplier
        credit_metadata["spacetime_factors"] = spacetime_factors
        
        credit = CarbonCredit(
            id=credit_id,
            owner_address=owner_address,
            amount=adjusted_amount,
            source_type=source_type,
            verification_status="verified" if random.random() < self.VERIFICATION_THRESHOLD else "pending",
            created_at=datetime.now().isoformat(),
            metadata=credit_metadata,
        )
        
        self.carbon_credits[credit_id] = credit
        
        ccxp_reward = adjusted_amount * 1.0
        treasury = self.wallets.get(self.contract_addresses.get("Treasury"))
        owner_wallet = self.wallets.get(owner_address)
        
        if treasury and owner_wallet:
            if treasury.balance.get("CCXP", 0) >= ccxp_reward:
                owner_wallet.balance["CCXP"] = owner_wallet.balance.get("CCXP", 0) + ccxp_reward
                treasury.balance["CCXP"] -= ccxp_reward
                self.ccxp_circulating += ccxp_reward
        
        if owner_address in self.user_activities:
            if self._is_tree_planting_activity(source_type):
                self.user_activities[owner_address]["wind_planting"] += 1
            self.user_activities[owner_address]["total_actions"] += 1
        
        if owner_address in self.user_carbon_contributions:
            self.user_carbon_contributions[owner_address] += adjusted_amount
        
        return {
            "success": True,
            "credit_id": credit_id,
            "base_amount": amount,
            "amount": adjusted_amount,
            "spacetime_multiplier": multiplier,
            "spacetime_factors": spacetime_factors,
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
    
    def _update_activity_counters(
        self,
        user_address: str,
        activity_type: str,
        metadata: Dict[str, Any] = None,
    ) -> Dict[str, int]:
        if user_address not in self.user_activities:
            self.user_activities[user_address] = {
                "wind_planting": 0,
                "dust_delivery": 0,
                "elderly_check": 0,
                "total_actions": 0,
                "extreme_weather": 0,
                "labor_actions": 0,
                "spring_planting_actions": 0,
            }
        
        activity_mapping = {
            "wind_planting": "wind_planting",
            "tree_planting": "wind_planting",
            "dust_delivery": "dust_delivery",
            "elderly_check": "elderly_check",
            "extreme_weather": "extreme_weather",
        }
        
        if activity_type in activity_mapping:
            counter_type = activity_mapping[activity_type]
            self.user_activities[user_address][counter_type] += 1
        
        if self._is_tree_planting_activity(activity_type):
            self.user_activities[user_address]["spring_planting_actions"] += 1
        
        if self._semantic_match_for_labor(activity_type, metadata):
            self.user_activities[user_address]["labor_actions"] += 1
        
        self.user_activities[user_address]["total_actions"] += 1
        
        return self.user_activities[user_address]
    
    def _check_achievement_eligibility(
        self,
        user_address: str,
        activity_type: str,
        metadata: Dict[str, Any] = None,
    ) -> List[str]:
        eligible_achievements = []
        seasonal_achievements = []
        regular_achievements = []
        
        for ach_type, ach_info in self.ACHIEVEMENT_TYPES.items():
            criteria = ach_info["criteria"]
            actual_count = 0
            
            if criteria["type"] == "carbon_contribution":
                actual_count = self.user_carbon_contributions.get(user_address, 0)
            else:
                actual_count = self.user_activities.get(user_address, {}).get(criteria["type"], 0)
            
            if actual_count == criteria["count"]:
                if ach_info.get("seasonal", False):
                    semantic_triggers = ach_info.get("semantic_triggers", [])
                    
                    if semantic_triggers == "GENERAL_LABOR_TRIGGERS":
                        semantic_triggers = self.GENERAL_LABOR_TRIGGERS
                    
                    activity_lower = activity_type.lower()
                    for trigger in semantic_triggers:
                        if trigger.lower() in activity_lower:
                            seasonal_achievements.append(ach_type)
                            break
                    else:
                        if metadata:
                            desc = metadata.get("description", "")
                            for trigger in semantic_triggers:
                                if trigger.lower() in desc.lower():
                                    seasonal_achievements.append(ach_type)
                                    break
                else:
                    regular_achievements.append(ach_type)
        
        eligible_achievements = seasonal_achievements + regular_achievements
        
        return eligible_achievements
    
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
                "labor_actions": 0,
                "spring_planting_actions": 0,
            }
        
        spacetime_info = {
            "is_changchun": self._is_changchun_location(),
            "is_spring_reforestation": self._is_spring_reforestation_period(),
            "is_tree_activity": self._is_tree_planting_activity(activity_type),
            "is_labor_activity": self._semantic_match_for_labor(activity_type, metadata),
        }
        
        multiplier, spacetime_factors = self._get_spacetime_multiplier(
            activity_type=activity_type,
            metadata=metadata,
        )
        
        adjusted_carbon = carbon_contribution * multiplier
        
        activity_counters = self._update_activity_counters(
            user_address=user_address,
            activity_type=activity_type,
            metadata=metadata,
        )
        
        if adjusted_carbon > 0 and user_address in self.user_carbon_contributions:
            self.user_carbon_contributions[user_address] += adjusted_carbon
        
        eligible_achievements = self._check_achievement_eligibility(
            user_address=user_address,
            activity_type=activity_type,
            metadata=metadata,
        )
        
        achievements_earned = []
        for ach_type in eligible_achievements:
            nft_result = self.mint_achievement_nft(user_address, ach_type)
            if nft_result.get("success"):
                achievements_earned.append(nft_result)
        
        return {
            "success": True,
            "activity_type": activity_type,
            "base_carbon_contribution": carbon_contribution,
            "adjusted_carbon_contribution": adjusted_carbon,
            "spacetime_multiplier": multiplier,
            "spacetime_factors": spacetime_factors,
            "spacetime_info": spacetime_info,
            "activity_counters": {
                "wind_planting": activity_counters.get("wind_planting", 0),
                "dust_delivery": activity_counters.get("dust_delivery", 0),
                "elderly_check": activity_counters.get("elderly_check", 0),
                "total_actions": activity_counters.get("total_actions", 0),
                "extreme_weather": activity_counters.get("extreme_weather", 0),
                "labor_actions": activity_counters.get("labor_actions", 0),
                "spring_planting_actions": activity_counters.get("spring_planting_actions", 0),
            },
            "achievements_earned": achievements_earned,
            "seasonal_achievements_checked": [
                ach for ach in eligible_achievements
                if self.ACHIEVEMENT_TYPES[ach].get("seasonal", False)
            ],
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
