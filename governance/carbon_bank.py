from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
import uuid

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CARBON_BANK_CONFIG


class TransactionType(Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    EARNED = "earned"
    SPENT = "spent"
    LOAN_TAKEN = "loan_taken"
    LOAN_REPAID = "loan_repaid"
    INTEREST_EARNED = "interest_earned"
    INTEREST_CHARGED = "interest_charged"


class ItemCategory(Enum):
    SURVIVAL = "survival"
    MEDICAL = "medical"
    WARMTH = "warmth"
    COMMUNICATION = "communication"
    PROTECTION = "protection"


@dataclass
class Transaction:
    id: str
    type: TransactionType
    amount_ccp: float
    balance_after: float
    timestamp: str
    description: str
    reference_id: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class Loan:
    id: str
    borrower_id: str
    principal_ccp: float
    interest_rate: float
    term_days: int
    start_date: str
    due_date: str
    status: str = "active"
    repaid_amount: float = 0.0
    last_payment_date: Optional[str] = None


@dataclass
class EmergencyItem:
    id: str
    name: str
    description: str
    cost_ccp: int
    category: ItemCategory
    stock: int
    critical_level: int = 5
    is_available: bool = True


@dataclass
class Account:
    user_id: str
    balance_ccp: float = 0.0
    total_earned: float = 0.0
    total_spent: float = 0.0
    transactions: List[Transaction] = field(default_factory=list)
    loans: List[Loan] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_updated: Optional[str] = None


class CarbonBank:
    def __init__(self):
        self.config = CARBON_BANK_CONFIG
        self.currency = self.config.get("currency", "碳汇积分 (CCP)")
        
        self.conversion_rates = self.config.get("conversion_rate", {})
        self.interest_rates = self.config.get("interest_rates", {"savings": 0.05, "loan": 0.15})
        self.max_loan_ccp = self.config.get("max_loan_ccp", 500)
        self.loan_term_days = self.config.get("loan_term_days", 30)
        
        self._accounts: Dict[str, Account] = {}
        self._emergency_items: Dict[str, EmergencyItem] = {}
        self._initialize_emergency_items()
        
        self._community_account = Account(user_id="community_pool")
        self._accounts["community_pool"] = self._community_account
        
        self._default_user = "resident_001"
    
    def _initialize_emergency_items(self):
        items_config = self.config.get("emergency_items", [])
        
        for item_config in items_config:
            item = EmergencyItem(
                id=item_config["id"],
                name=item_config["name"],
                description=item_config["description"],
                cost_ccp=item_config["cost_ccp"],
                category=self._determine_category(item_config["id"]),
                stock=item_config["stock"],
                critical_level=item_config.get("stock", 10) // 2,
            )
            self._emergency_items[item.id] = item
    
    def _determine_category(self, item_id: str) -> ItemCategory:
        category_mapping = {
            "item_001": ItemCategory.SURVIVAL,
            "item_002": ItemCategory.SURVIVAL,
            "item_003": ItemCategory.WARMTH,
            "item_004": ItemCategory.MEDICAL,
            "item_005": ItemCategory.PROTECTION,
            "item_006": ItemCategory.COMMUNICATION,
        }
        return category_mapping.get(item_id, ItemCategory.SURVIVAL)
    
    def get_or_create_account(self, user_id: str = None) -> Account:
        user_id = user_id or self._default_user
        
        if user_id not in self._accounts:
            self._accounts[user_id] = Account(user_id=user_id)
        
        return self._accounts[user_id]
    
    def deposit(
        self,
        amount_ccp: float,
        user_id: str = None,
        source: str = "carbon_absorption",
        description: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if amount_ccp <= 0:
            return {"success": False, "error": "Deposit amount must be positive"}
        
        transaction_id = str(uuid.uuid4())
        account.balance_ccp += amount_ccp
        account.total_earned += amount_ccp
        account.last_updated = datetime.now().isoformat()
        
        transaction = Transaction(
            id=transaction_id,
            type=TransactionType.DEPOSIT,
            amount_ccp=amount_ccp,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=description or f"存入 {amount_ccp} CCP",
            metadata={"source": source},
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "account_info": self._account_to_summary(account),
        }
    
    def earn_points(
        self,
        amount_ccp: float,
        user_id: str = None,
        activity_type: str = "eco_action",
        activity_description: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if amount_ccp <= 0:
            return {"success": False, "error": "Earned amount must be positive"}
        
        transaction_id = str(uuid.uuid4())
        account.balance_ccp += amount_ccp
        account.total_earned += amount_ccp
        account.last_updated = datetime.now().isoformat()
        
        transaction = Transaction(
            id=transaction_id,
            type=TransactionType.EARNED,
            amount_ccp=amount_ccp,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=activity_description or f"通过环保行动获得 {amount_ccp} CCP",
            metadata={"activity_type": activity_type},
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "account_info": self._account_to_summary(account),
            "conversion_info": self._get_conversion_info(amount_ccp),
        }
    
    def convert_carbon_to_ccp(
        self,
        carbon_kg: float,
        user_id: str = None
    ) -> Dict[str, Any]:
        rate = self.conversion_rates.get("carbon_kg_to_ccp", 1)
        ccp_earned = carbon_kg * rate
        
        return self.earn_points(
            amount_ccp=ccp_earned,
            user_id=user_id,
            activity_type="carbon_absorption",
            activity_description=f"碳吸收 {carbon_kg} kg 转换为 {ccp_earned} CCP"
        )
    
    def get_balance(self, user_id: str = None) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        return {
            "success": True,
            "user_id": account.user_id,
            "balance_ccp": round(account.balance_ccp, 2),
            "currency": self.currency,
            "total_earned": round(account.total_earned, 2),
            "total_spent": round(account.total_spent, 2),
            "equivalent_items": self._calculate_equivalent_items(account.balance_ccp),
            "last_updated": account.last_updated,
        }
    
    def _calculate_equivalent_items(self, balance_ccp: float) -> List[Dict]:
        equivalents = []
        for item in self._emergency_items.values():
            if item.cost_ccp > 0:
                equivalents.append({
                    "item_id": item.id,
                    "item_name": item.name,
                    "quantity": int(balance_ccp // item.cost_ccp),
                    "cost_per_item": item.cost_ccp,
                })
        
        return sorted(equivalents, key=lambda x: x["quantity"], reverse=True)
    
    def get_emergency_items(self) -> List[Dict]:
        return [
            {
                "id": item.id,
                "name": item.name,
                "description": item.description,
                "cost_ccp": item.cost_ccp,
                "category": item.category.value,
                "stock": item.stock,
                "critical_level": item.critical_level,
                "is_low_stock": item.stock <= item.critical_level,
                "is_available": item.is_available and item.stock > 0,
            }
            for item in self._emergency_items.values()
        ]
    
    def purchase_emergency_item(
        self,
        item_id: str,
        quantity: int = 1,
        user_id: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if item_id not in self._emergency_items:
            return {"success": False, "error": "Item not found"}
        
        item = self._emergency_items[item_id]
        
        if not item.is_available:
            return {"success": False, "error": "Item not available"}
        
        if item.stock < quantity:
            return {
                "success": False,
                "error": f"Insufficient stock: available {item.stock}, requested {quantity}"
            }
        
        total_cost = item.cost_ccp * quantity
        
        if account.balance_ccp < total_cost:
            return {
                "success": False,
                "error": f"Insufficient balance: have {account.balance_ccp}, need {total_cost}",
                "current_balance": account.balance_ccp,
                "required_amount": total_cost,
            }
        
        transaction_id = str(uuid.uuid4())
        account.balance_ccp -= total_cost
        account.total_spent += total_cost
        account.last_updated = datetime.now().isoformat()
        
        item.stock -= quantity
        
        transaction = Transaction(
            id=transaction_id,
            type=TransactionType.SPENT,
            amount_ccp=total_cost,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=f"购买 {quantity} 份 {item.name}",
            metadata={
                "item_id": item_id,
                "item_name": item.name,
                "quantity": quantity,
                "cost_per_item": item.cost_ccp,
            },
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "message": f"成功购买 {quantity} 份 {item.name}",
            "transaction": self._transaction_to_dict(transaction),
            "purchase_details": {
                "item_id": item_id,
                "item_name": item.name,
                "quantity": quantity,
                "total_cost_ccp": total_cost,
                "remaining_stock": item.stock,
            },
            "new_balance": account.balance_ccp,
        }
    
    def take_loan(
        self,
        amount_ccp: float,
        user_id: str = None,
        reason: str = "emergency"
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if amount_ccp <= 0:
            return {"success": False, "error": "Loan amount must be positive"}
        
        if amount_ccp > self.max_loan_ccp:
            return {
                "success": False,
                "error": f"Loan amount exceeds maximum: requested {amount_ccp}, max {self.max_loan_ccp}",
                "max_allowed": self.max_loan_ccp,
            }
        
        active_loans = [l for l in account.loans if l.status == "active"]
        if active_loans:
            return {
                "success": False,
                "error": "You have an active loan. Please repay it first.",
                "active_loan": self._loan_to_dict(active_loans[0]),
            }
        
        loan_id = str(uuid.uuid4())
        now = datetime.now()
        due_date = now + timedelta(days=self.loan_term_days)
        
        loan = Loan(
            id=loan_id,
            borrower_id=user_id or self._default_user,
            principal_ccp=amount_ccp,
            interest_rate=self.interest_rates["loan"],
            term_days=self.loan_term_days,
            start_date=now.isoformat(),
            due_date=due_date.isoformat(),
            status="active",
        )
        
        account.balance_ccp += amount_ccp
        account.loans.append(loan)
        account.last_updated = datetime.now().isoformat()
        
        transaction = Transaction(
            id=str(uuid.uuid4()),
            type=TransactionType.LOAN_TAKEN,
            amount_ccp=amount_ccp,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=f"获得贷款 {amount_ccp} CCP",
            reference_id=loan_id,
            metadata={
                "reason": reason,
                "interest_rate": loan.interest_rate,
                "due_date": loan.due_date,
            },
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "message": f"成功获得 {amount_ccp} CCP 贷款",
            "loan": self._loan_to_dict(loan),
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "repayment_info": {
                "total_repayment": round(amount_ccp * (1 + loan.interest_rate), 2),
                "principal": amount_ccp,
                "interest": round(amount_ccp * loan.interest_rate, 2),
                "due_date": loan.due_date,
            },
        }
    
    def repay_loan(
        self,
        loan_id: str,
        amount_ccp: float = None,
        user_id: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        loan = next((l for l in account.loans if l.id == loan_id), None)
        if not loan:
            return {"success": False, "error": "Loan not found"}
        
        if loan.status != "active":
            return {"success": False, "error": f"Loan is not active: status={loan.status}"}
        
        total_owed = loan.principal_ccp * (1 + loan.interest_rate)
        amount_to_repay = amount_ccp if amount_ccp else total_owed
        
        if amount_to_repay < total_owed and amount_ccp is not None:
            amount_to_repay = min(amount_to_repay, total_owed)
        
        if account.balance_ccp < amount_to_repay:
            return {
                "success": False,
                "error": f"Insufficient balance: have {account.balance_ccp}, need {amount_to_repay}",
                "current_balance": account.balance_ccp,
                "required_amount": amount_to_repay,
            }
        
        account.balance_ccp -= amount_to_repay
        account.total_spent += amount_to_repay
        loan.repaid_amount += amount_to_repay
        loan.last_payment_date = datetime.now().isoformat()
        
        if loan.repaid_amount >= total_owed - 0.01:
            loan.status = "repaid"
        
        transaction = Transaction(
            id=str(uuid.uuid4()),
            type=TransactionType.LOAN_REPAID,
            amount_ccp=amount_to_repay,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=f"偿还贷款 {amount_to_repay} CCP",
            reference_id=loan_id,
            metadata={
                "loan_status": loan.status,
                "total_repaid": loan.repaid_amount,
            },
        )
        account.transactions.append(transaction)
        account.last_updated = datetime.now().isoformat()
        
        return {
            "success": True,
            "message": f"成功偿还 {amount_to_repay} CCP 贷款",
            "loan": self._loan_to_dict(loan),
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "is_fully_repaid": loan.status == "repaid",
        }
    
    def get_transaction_history(
        self,
        user_id: str = None,
        limit: int = 20,
        transaction_type: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        transactions = account.transactions
        
        if transaction_type:
            try:
                filter_type = TransactionType(transaction_type)
                transactions = [t for t in transactions if t.type == filter_type]
            except ValueError:
                pass
        
        transactions = transactions[-limit:] if len(transactions) > limit else transactions
        transactions = list(reversed(transactions))
        
        return {
            "success": True,
            "user_id": account.user_id,
            "total_transactions": len(account.transactions),
            "returned_count": len(transactions),
            "transactions": [self._transaction_to_dict(t) for t in transactions],
        }
    
    def get_loans(
        self,
        user_id: str = None,
        include_repaid: bool = False
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        loans = account.loans
        if not include_repaid:
            loans = [l for l in loans if l.status == "active"]
        
        return {
            "success": True,
            "user_id": account.user_id,
            "loans_count": len(loans),
            "loans": [self._loan_to_dict(l) for l in loans],
            "total_outstanding": sum(
                l.principal_ccp * (1 + l.interest_rate) - l.repaid_amount
                for l in loans if l.status == "active"
            ),
        }
    
    def apply_savings_interest(self, user_id: str = None) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if account.balance_ccp <= 0:
            return {"success": False, "error": "No balance to earn interest"}
        
        interest_rate = self.interest_rates["savings"]
        interest_amount = account.balance_ccp * interest_rate / 365
        
        account.balance_ccp += interest_amount
        account.total_earned += interest_amount
        account.last_updated = datetime.now().isoformat()
        
        transaction = Transaction(
            id=str(uuid.uuid4()),
            type=TransactionType.INTEREST_EARNED,
            amount_ccp=interest_amount,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=f"存款利息收益 {interest_amount} CCP",
            metadata={
                "interest_rate": interest_rate,
                "calculation_basis": "daily",
            },
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "message": f"获得存款利息 {interest_amount} CCP",
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "interest_rate": interest_rate,
        }
    
    def get_community_pool(self) -> Dict[str, Any]:
        return {
            "success": True,
            "pool_name": "社区应急物资共享池",
            "pool_balance": self._community_account.balance_ccp,
            "pool_transactions_count": len(self._community_account.transactions),
            "emergency_items": self.get_emergency_items(),
            "pool_purpose": "用于社区应急响应和互助",
        }
    
    def contribute_to_pool(
        self,
        amount_ccp: float,
        user_id: str = None,
        note: str = None
    ) -> Dict[str, Any]:
        account = self.get_or_create_account(user_id)
        
        if account.balance_ccp < amount_ccp:
            return {
                "success": False,
                "error": f"Insufficient balance: have {account.balance_ccp}, need {amount_ccp}"
            }
        
        account.balance_ccp -= amount_ccp
        account.total_spent += amount_ccp
        self._community_account.balance_ccp += amount_ccp
        
        transaction = Transaction(
            id=str(uuid.uuid4()),
            type=TransactionType.SPENT,
            amount_ccp=amount_ccp,
            balance_after=account.balance_ccp,
            timestamp=datetime.now().isoformat(),
            description=note or f"向社区应急池捐赠 {amount_ccp} CCP",
            metadata={"contribution_to": "community_pool"},
        )
        account.transactions.append(transaction)
        
        return {
            "success": True,
            "message": f"成功向社区应急池捐赠 {amount_ccp} CCP",
            "transaction": self._transaction_to_dict(transaction),
            "new_balance": account.balance_ccp,
            "pool_balance": self._community_account.balance_ccp,
        }
    
    def _get_conversion_info(self, amount_ccp: float) -> Dict:
        info = {
            "ccp_amount": amount_ccp,
            "carbon_equivalent_kg": amount_ccp / self.conversion_rates.get("carbon_kg_to_ccp", 1),
            "emergency_items": [],
        }
        
        for item in self._emergency_items.values():
            if item.cost_ccp > 0:
                info["emergency_items"].append({
                    "item_name": item.name,
                    "quantity": int(amount_ccp // item.cost_ccp),
                    "cost_per_item": item.cost_ccp,
                })
        
        return info
    
    def _transaction_to_dict(self, transaction: Transaction) -> Dict:
        return {
            "id": transaction.id,
            "type": transaction.type.value,
            "amount_ccp": round(transaction.amount_ccp, 2),
            "balance_after": round(transaction.balance_after, 2),
            "timestamp": transaction.timestamp,
            "description": transaction.description,
            "reference_id": transaction.reference_id,
            "metadata": transaction.metadata,
        }
    
    def _loan_to_dict(self, loan: Loan) -> Dict:
        total_owed = loan.principal_ccp * (1 + loan.interest_rate)
        remaining = max(0, total_owed - loan.repaid_amount)
        
        return {
            "id": loan.id,
            "borrower_id": loan.borrower_id,
            "principal_ccp": round(loan.principal_ccp, 2),
            "interest_rate": loan.interest_rate,
            "term_days": loan.term_days,
            "start_date": loan.start_date,
            "due_date": loan.due_date,
            "status": loan.status,
            "repaid_amount": round(loan.repaid_amount, 2),
            "remaining_amount": round(remaining, 2),
            "total_owed": round(total_owed, 2),
            "last_payment_date": loan.last_payment_date,
        }
    
    def _account_to_summary(self, account: Account) -> Dict:
        return {
            "user_id": account.user_id,
            "balance_ccp": round(account.balance_ccp, 2),
            "total_earned": round(account.total_earned, 2),
            "total_spent": round(account.total_spent, 2),
            "transaction_count": len(account.transactions),
            "active_loans_count": len([l for l in account.loans if l.status == "active"]),
            "created_at": account.created_at,
            "last_updated": account.last_updated,
        }
    
    def get_summary(self) -> Dict[str, Any]:
        total_accounts = len(self._accounts)
        total_balance = sum(a.balance_ccp for a in self._accounts.values())
        total_earned = sum(a.total_earned for a in self._accounts.values())
        total_spent = sum(a.total_spent for a in self._accounts.values())
        
        active_loans = []
        for account in self._accounts.values():
            active_loans.extend([l for l in account.loans if l.status == "active"])
        
        low_stock_items = [
            {"id": i.id, "name": i.name, "stock": i.stock, "critical_level": i.critical_level}
            for i in self._emergency_items.values()
            if i.stock <= i.critical_level
        ]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "bank_info": {
                "name": "碳汇银行",
                "currency": self.currency,
                "conversion_rates": self.conversion_rates,
                "interest_rates": self.interest_rates,
                "max_loan_ccp": self.max_loan_ccp,
                "loan_term_days": self.loan_term_days,
            },
            "statistics": {
                "total_accounts": total_accounts,
                "total_balance_ccp": round(total_balance, 2),
                "total_earned_ccp": round(total_earned, 2),
                "total_spent_ccp": round(total_spent, 2),
                "active_loans_count": len(active_loans),
                "total_outstanding_loans_ccp": round(
                    sum(l.principal_ccp * (1 + l.interest_rate) - l.repaid_amount for l in active_loans), 2
                ),
            },
            "emergency_inventory": {
                "total_items": len(self._emergency_items),
                "low_stock_count": len(low_stock_items),
                "low_stock_items": low_stock_items,
            },
            "community_pool": {
                "balance_ccp": round(self._community_account.balance_ccp, 2),
                "purpose": "社区应急响应和互助",
            },
            "cross_period_exchange_protocol": {
                "description": "跨期置换协议：环保行为获得的积分可在应急时置换物资",
                "mechanism": {
                    "earn_phase": "日常环保行为 → 碳汇积分",
                    "save_phase": "积分存入账户 → 累积利息",
                    "exchange_phase": "应急时 → 置换物资或申请贷款",
                    "contribute_phase": "可捐赠至社区应急池",
                },
                "behavioral_economics_design": {
                    "loss_aversion": "积分与生存物资挂钩，增强储蓄动力",
                    "delayed_reward": "平时储蓄，应急时使用",
                    "social_nudge": "社区共享池促进互助行为",
                },
            },
        }


if __name__ == "__main__":
    print("测试碳汇银行跨期置换协议...")
    
    bank = CarbonBank()
    
    print("\n1. 银行信息:")
    summary = bank.get_summary()
    print(f"   名称: {summary['bank_info']['name']}")
    print(f"   货币: {summary['bank_info']['currency']}")
    print(f"   存款利率: {summary['bank_info']['interest_rates']['savings']*100}%")
    print(f"   贷款利率: {summary['bank_info']['interest_rates']['loan']*100}%")
    print(f"   最高贷款额: {summary['bank_info']['max_loan_ccp']} CCP")
    
    print("\n2. 跨期置换协议说明:")
    protocol = summary["cross_period_exchange_protocol"]
    print(f"   描述: {protocol['description']}")
    print(f"   机制:")
    for phase, desc in protocol["mechanism"].items():
        print(f"     {phase}: {desc}")
    
    print("\n3. 应急物资列表:")
    items = bank.get_emergency_items()
    for item in items:
        stock_status = "库存充足" if not item["is_low_stock"] else f"库存不足 ({item['stock']}/{item['critical_level']})"
        print(f"   [{item['category']}] {item['id']}: {item['name']}")
        print(f"     描述: {item['description']}")
        print(f"     价格: {item['cost_ccp']} CCP, 库存: {item['stock']} ({stock_status})")
    
    print("\n4. 创建账户并存入积分:")
    result = bank.deposit(
        amount_ccp=100.0,
        user_id="test_user_001",
        source="carbon_absorption",
        description="碳吸收转换积分"
    )
    
    if result["success"]:
        print(f"   成功存入 {result['transaction']['amount_ccp']} CCP")
        print(f"   当前余额: {result['new_balance']} CCP")
    
    print("\n5. 查询余额:")
    balance = bank.get_balance(user_id="test_user_001")
    print(f"   用户: {balance['user_id']}")
    print(f"   余额: {balance['balance_ccp']} {balance['currency']}")
    print(f"   总获得: {balance['total_earned']} CCP")
    print(f"   总消费: {balance['total_spent']} CCP")
    
    print(f"\n   可置换物资:")
    for eq in balance["equivalent_items"][:3]:
        print(f"     {eq['item_name']}: {eq['quantity']}份 ({eq['cost_per_item']}CCP/份)")
    
    print("\n6. 购买应急物资 (N95口罩):")
    purchase = bank.purchase_emergency_item(
        item_id="item_005",
        quantity=3,
        user_id="test_user_001"
    )
    
    if purchase["success"]:
        print(f"   成功: {purchase['message']}")
        details = purchase["purchase_details"]
        print(f"   物品: {details['item_name']}")
        print(f"   数量: {details['quantity']}份")
        print(f"   总花费: {details['total_cost_ccp']} CCP")
        print(f"   剩余库存: {details['remaining_stock']}份")
        print(f"   账户余额: {purchase['new_balance']} CCP")
    else:
        print(f"   失败: {purchase.get('error')}")
    
    print("\n7. 申请贷款:")
    loan = bank.take_loan(
        amount_ccp=150.0,
        user_id="test_user_001",
        reason="emergency_purchase"
    )
    
    if loan["success"]:
        print(f"   成功: {loan['message']}")
        print(f"   贷款ID: {loan['loan']['id']}")
        print(f"   本金: {loan['loan']['principal_ccp']} CCP")
        print(f"   利率: {loan['loan']['interest_rate']*100}%")
        print(f"   期限: {loan['loan']['term_days']}天")
        print(f"   到期日: {loan['repayment_info']['due_date']}")
        print(f"   总还款额: {loan['repayment_info']['total_repayment']} CCP")
        print(f"   账户余额: {loan['new_balance']} CCP")
    
    print("\n8. 查询贷款:")
    loans = bank.get_loans(user_id="test_user_001")
    print(f"   活跃贷款数: {loans['loans_count']}")
    print(f"   总欠款: {loans['total_outstanding']} CCP")
    
    print("\n9. 偿还贷款:")
    if loans["loans"]:
        loan_id = loans["loans"][0]["id"]
        repayment = bank.repay_loan(
            loan_id=loan_id,
            user_id="test_user_001"
        )
        
        if repayment["success"]:
            print(f"   成功: {repayment['message']}")
            print(f"   还款状态: {'已还清' if repayment['is_fully_repaid'] else '部分还款'}")
            print(f"   账户余额: {repayment['new_balance']} CCP")
    
    print("\n10. 查询交易历史:")
    history = bank.get_transaction_history(
        user_id="test_user_001",
        limit=10
    )
    
    print(f"   总交易数: {history['total_transactions']}")
    print(f"   最近交易:")
    for t in history["transactions"][:5]:
        print(f"     [{t['type']}] {t['description']}")
        print(f"       金额: {t['amount_ccp']} CCP, 余额: {t['balance_after']} CCP")
        print(f"       时间: {t['timestamp']}")
    
    print("\n11. 社区应急池:")
    pool = bank.get_community_pool()
    print(f"   名称: {pool['pool_name']}")
    print(f"   余额: {pool['pool_balance']} CCP")
    print(f"   用途: {pool['pool_purpose']}")
    
    print("\n12. 向社区应急池捐赠:")
    donation = bank.contribute_to_pool(
        amount_ccp=20.0,
        user_id="test_user_001",
        note="支持社区应急响应"
    )
    
    if donation["success"]:
        print(f"   成功: {donation['message']}")
        print(f"   个人余额: {donation['new_balance']} CCP")
        print(f"   社区池余额: {donation['pool_balance']} CCP")
    
    print("\n13. 银行统计摘要:")
    stats = bank.get_summary()["statistics"]
    print(f"   总账户数: {stats['total_accounts']}")
    print(f"   总余额: {stats['total_balance_ccp']} CCP")
    print(f"   总获得积分: {stats['total_earned_ccp']} CCP")
    print(f"   总消费积分: {stats['total_spent_ccp']} CCP")
    print(f"   活跃贷款数: {stats['active_loans_count']}")
    print(f"   总欠款: {stats['total_outstanding_loans_ccp']} CCP")
    
    print("\n14. 行为经济学设计:")
    behavioral = summary["cross_period_exchange_protocol"]["behavioral_economics_design"]
    for key, desc in behavioral.items():
        print(f"   {key}: {desc}")
