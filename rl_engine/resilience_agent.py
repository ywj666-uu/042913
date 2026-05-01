from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import math
import sys
import os
from collections import deque

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False

from rl_engine.climate_gym import ClimateResilienceGym, ActionType, EnvironmentState


class SimpleQNetwork:
    def __init__(
        self,
        input_dim: int,
        hidden_dim: int,
        output_dim: int,
        learning_rate: float = 0.001,
        device: str = None,
    ):
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.learning_rate = learning_rate
        
        if device is None:
            if PYTORCH_AVAILABLE:
                self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            else:
                self.device = "cpu"
        else:
            self.device = device
        
        if PYTORCH_AVAILABLE:
            self.model = nn.Sequential(
                nn.Linear(input_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, output_dim),
            ).to(self.device)
            
            self.target_model = nn.Sequential(
                nn.Linear(input_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, output_dim),
            ).to(self.device)
            
            self.target_model.load_state_dict(self.model.state_dict())
            self.optimizer = optim.Adam(self.model.parameters(), lr=learning_rate)
            self.criterion = nn.MSELoss()
        else:
            self.weights = {}
            self._init_numpy_weights()
        
        self.training_steps = 0
    
    def _init_numpy_weights(self):
        if NUMPY_AVAILABLE:
            lim1 = np.sqrt(6.0 / (self.input_dim + self.hidden_dim))
            self.weights["W1"] = np.random.uniform(-lim1, lim1, (self.input_dim, self.hidden_dim))
            self.weights["b1"] = np.zeros(self.hidden_dim)
            
            lim2 = np.sqrt(6.0 / (self.hidden_dim + self.hidden_dim))
            self.weights["W2"] = np.random.uniform(-lim2, lim2, (self.hidden_dim, self.hidden_dim))
            self.weights["b2"] = np.zeros(self.hidden_dim)
            
            lim3 = np.sqrt(6.0 / (self.hidden_dim + self.output_dim))
            self.weights["W3"] = np.random.uniform(-lim3, lim3, (self.hidden_dim, self.output_dim))
            self.weights["b3"] = np.zeros(self.output_dim)
    
    def forward(self, state: Any) -> Any:
        if PYTORCH_AVAILABLE:
            if isinstance(state, list):
                state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)
            else:
                state_tensor = state
            return self.model(state_tensor)
        elif NUMPY_AVAILABLE:
            if isinstance(state, list):
                x = np.array(state, dtype=np.float32)
            else:
                x = state
            
            x = np.maximum(0, x @ self.weights["W1"] + self.weights["b1"])
            x = np.maximum(0, x @ self.weights["W2"] + self.weights["b2"])
            x = x @ self.weights["W3"] + self.weights["b3"]
            return x
        else:
            return [0.0] * self.output_dim
    
    def predict(self, state: List[float], epsilon: float = 0.0) -> int:
        if random.random() < epsilon:
            return random.randint(0, self.output_dim - 1)
        
        q_values = self.forward(state)
        
        if PYTORCH_AVAILABLE:
            with torch.no_grad():
                return q_values.argmax().item()
        else:
            if isinstance(q_values, list):
                return q_values.index(max(q_values))
            return int(np.argmax(q_values))
    
    def train_step(
        self,
        states: List,
        actions: List[int],
        rewards: List[float],
        next_states: List,
        dones: List[bool],
        gamma: float = 0.99,
    ) -> float:
        if not PYTORCH_AVAILABLE:
            return 0.0
        
        batch_size = len(states)
        
        states_tensor = torch.FloatTensor(states).to(self.device)
        actions_tensor = torch.LongTensor(actions).to(self.device)
        rewards_tensor = torch.FloatTensor(rewards).to(self.device)
        next_states_tensor = torch.FloatTensor(next_states).to(self.device)
        dones_tensor = torch.FloatTensor(dones).to(self.device)
        
        current_q = self.model(states_tensor).gather(1, actions_tensor.unsqueeze(1)).squeeze(1)
        
        with torch.no_grad():
            next_q = self.target_model(next_states_tensor).max(1)[0]
            target_q = rewards_tensor + gamma * next_q * (1 - dones_tensor)
        
        loss = self.criterion(current_q, target_q)
        
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        
        self.training_steps += 1
        
        return loss.item()
    
    def update_target_network(self):
        if PYTORCH_AVAILABLE:
            self.target_model.load_state_dict(self.model.state_dict())
    
    def save(self, path: str):
        if PYTORCH_AVAILABLE:
            torch.save({
                "model_state_dict": self.model.state_dict(),
                "optimizer_state_dict": self.optimizer.state_dict(),
                "training_steps": self.training_steps,
                "config": {
                    "input_dim": self.input_dim,
                    "hidden_dim": self.hidden_dim,
                    "output_dim": self.output_dim,
                    "learning_rate": self.learning_rate,
                },
            }, path)
        elif NUMPY_AVAILABLE:
            np.savez(path, **self.weights)
    
    def load(self, path: str):
        if PYTORCH_AVAILABLE and os.path.exists(path):
            checkpoint = torch.load(path, map_location=self.device)
            self.model.load_state_dict(checkpoint["model_state_dict"])
            self.target_model.load_state_dict(checkpoint["model_state_dict"])
            self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
            self.training_steps = checkpoint.get("training_steps", 0)
        elif NUMPY_AVAILABLE and os.path.exists(path):
            data = np.load(path)
            for key in data.files:
                self.weights[key] = data[key]


class ReplayBuffer:
    def __init__(self, capacity: int = 10000):
        self.buffer = deque(maxlen=capacity)
    
    def push(
        self,
        state: List[float],
        action: int,
        reward: float,
        next_state: List[float],
        done: bool,
    ):
        self.buffer.append((state, action, reward, next_state, done))
    
    def sample(self, batch_size: int) -> Tuple[List, List, List, List, List]:
        batch = random.sample(self.buffer, min(len(self.buffer), batch_size))
        
        states = []
        actions = []
        rewards = []
        next_states = []
        dones = []
        
        for exp in batch:
            states.append(exp[0])
            actions.append(exp[1])
            rewards.append(exp[2])
            next_states.append(exp[3])
            dones.append(exp[4])
        
        return states, actions, rewards, next_states, dones
    
    def __len__(self) -> int:
        return len(self.buffer)


class ResilienceAgent:
    def __init__(
        self,
        state_dim: int = 30,
        action_dim: int = 7,
        hidden_dim: int = 128,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        epsilon_start: float = 1.0,
        epsilon_end: float = 0.01,
        epsilon_decay: float = 0.995,
        buffer_capacity: int = 10000,
        batch_size: int = 64,
        target_update_freq: int = 100,
        device: str = None,
    ):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.gamma = gamma
        self.epsilon = epsilon_start
        self.epsilon_end = epsilon_end
        self.epsilon_decay = epsilon_decay
        self.batch_size = batch_size
        self.target_update_freq = target_update_freq
        
        self.q_network = SimpleQNetwork(
            input_dim=state_dim,
            hidden_dim=hidden_dim,
            output_dim=action_dim,
            learning_rate=learning_rate,
            device=device,
        )
        
        self.replay_buffer = ReplayBuffer(capacity=buffer_capacity)
        
        self.total_steps = 0
        self.episodes_completed = 0
        self.training_stats: List[Dict[str, Any]] = []
        
        self.action_meanings = {
            ActionType.DO_NOTHING: "保持现状",
            ActionType.DEPLOY_WIND_INSPECTORS: "部署防风巡查",
            ActionType.DEPLOY_DUST_SUPPLIES: "部署防尘物资",
            ActionType.ACTIVATE_ELDERLY_CHECK: "激活老人探访",
            ActionType.DEPLOY_ALL_RESOURCES: "部署全部资源",
            ActionType.ISSUE_EARLY_WARNING: "发布预警",
            ActionType.MOBILIZE_COMMUNITY: "动员社区",
        }
    
    def select_action(self, state: List[float], training: bool = True) -> int:
        if training:
            epsilon = self.epsilon
        else:
            epsilon = 0.0
        
        action = self.q_network.predict(state, epsilon)
        return action
    
    def step(
        self,
        state: List[float],
        action: int,
        reward: float,
        next_state: List[float],
        done: bool,
    ) -> Optional[float]:
        self.replay_buffer.push(state, action, reward, next_state, done)
        
        loss = None
        
        if len(self.replay_buffer) >= self.batch_size:
            states, actions, rewards, next_states, dones = self.replay_buffer.sample(self.batch_size)
            loss = self.q_network.train_step(
                states, actions, rewards, next_states, dones, self.gamma
            )
        
        if self.total_steps % self.target_update_freq == 0:
            self.q_network.update_target_network()
        
        self.total_steps += 1
        
        if done:
            self.episodes_completed += 1
            self.epsilon = max(
                self.epsilon_end,
                self.epsilon * self.epsilon_decay
            )
        
        return loss
    
    def train_on_environment(
        self,
        env: ClimateResilienceGym,
        num_episodes: int = 1000,
        max_steps_per_episode: int = None,
        render_every: int = None,
        verbose: bool = True,
    ) -> Dict[str, Any]:
        episode_rewards = []
        episode_losses = []
        
        if max_steps_per_episode is None:
            max_steps_per_episode = env.max_steps_per_episode
        
        for episode in range(num_episodes):
            state, info = env.reset()
            episode_reward = 0.0
            episode_loss = 0.0
            steps_in_episode = 0
            
            for step in range(max_steps_per_episode):
                action = self.select_action(state, training=True)
                next_state, reward, done, info = env.step(action)
                
                loss = self.step(state, action, reward, next_state, done)
                
                if loss is not None:
                    episode_loss += loss
                
                episode_reward += reward
                state = next_state
                steps_in_episode += 1
                
                if render_every is not None and (episode + 1) % render_every == 0 and step == 0:
                    env.render()
                
                if done:
                    break
            
            episode_rewards.append(episode_reward)
            episode_losses.append(episode_loss / steps_in_episode if steps_in_episode > 0 else 0.0)
            
            if verbose and (episode + 1) % 10 == 0:
                avg_reward = sum(episode_rewards[-10:]) / min(10, len(episode_rewards))
                print(f"Episode {episode + 1}/{num_episodes} - "
                      f"Reward: {episode_reward:.2f}, "
                      f"Avg Reward: {avg_reward:.2f}, "
                      f"Epsilon: {self.epsilon:.4f}, "
                      f"Steps: {steps_in_episode}")
            
            stat = {
                "episode": episode,
                "reward": episode_reward,
                "loss": episode_losses[-1],
                "epsilon": self.epsilon,
                "steps": steps_in_episode,
                "timestamp": datetime.now().isoformat(),
            }
            self.training_stats.append(stat)
        
        return {
            "total_episodes": num_episodes,
            "total_steps": self.total_steps,
            "episode_rewards": episode_rewards,
            "episode_losses": episode_losses,
            "final_epsilon": self.epsilon,
            "training_stats": self.training_stats,
        }
    
    def get_action_preferences(self, state: List[float]) -> Dict[str, float]:
        q_values = self.q_network.forward(state)
        
        if PYTORCH_AVAILABLE:
            with torch.no_grad():
                if isinstance(q_values, torch.Tensor):
                    if q_values.dim() > 1:
                        q_values = q_values.squeeze(0)
                    q_values = q_values.cpu().numpy()
        
        preferences = {}
        for i, (action, meaning) in enumerate(self.action_meanings.items()):
            if i < len(q_values):
                preferences[meaning] = float(q_values[i])
        
        return preferences
    
    def predict_aid_demand(self, weather_state: Dict[str, Any]) -> Dict[str, Any]:
        state_features = [
            weather_state.get("wind_level", 0) / 8.0,
            weather_state.get("wind_speed", 0) / 20.0,
            weather_state.get("aqi", 0) / 500.0,
            weather_state.get("pm25", 0) / 500.0,
            weather_state.get("temperature", 0) / 40.0,
            weather_state.get("humidity", 0) / 100.0,
            weather_state.get("severity_score", 0.5),
        ]
        
        is_high_wind = weather_state.get("events", {}).get("high_wind", False)
        is_dust_storm = weather_state.get("events", {}).get("dust_storm", False)
        is_cold_snap = weather_state.get("events", {}).get("cold_snap", False)
        
        state_features.extend([
            1.0 if is_high_wind else 0.0,
            1.0 if is_dust_storm else 0.0,
            1.0 if is_cold_snap else 0.0,
        ])
        
        while len(state_features) < 30:
            state_features.append(0.0)
        
        state_features = state_features[:30]
        
        predicted_action = self.select_action(state_features, training=False)
        action_meaning = self.action_meanings.get(ActionType(predicted_action), "未知")
        
        preferences = self.get_action_preferences(state_features)
        
        predicted_demand = {
            "wind_inspectors_needed": 0,
            "dust_supplies_needed": 0,
            "elderly_checks_needed": 0,
            "early_warning_needed": False,
            "community_mobilization_needed": False,
        }
        
        if predicted_action == ActionType.DEPLOY_WIND_INSPECTORS.value:
            predicted_demand["wind_inspectors_needed"] = 5
            predicted_demand["early_warning_needed"] = True
        elif predicted_action == ActionType.DEPLOY_DUST_SUPPLIES.value:
            predicted_demand["dust_supplies_needed"] = 8
            predicted_demand["early_warning_needed"] = True
        elif predicted_action == ActionType.ACTIVATE_ELDERLY_CHECK.value:
            predicted_demand["elderly_checks_needed"] = 3
        elif predicted_action == ActionType.DEPLOY_ALL_RESOURCES.value:
            predicted_demand["wind_inspectors_needed"] = 10
            predicted_demand["dust_supplies_needed"] = 10
            predicted_demand["elderly_checks_needed"] = 5
            predicted_demand["early_warning_needed"] = True
            predicted_demand["community_mobilization_needed"] = True
        elif predicted_action == ActionType.ISSUE_EARLY_WARNING.value:
            predicted_demand["early_warning_needed"] = True
        elif predicted_action == ActionType.MOBILIZE_COMMUNITY.value:
            predicted_demand["community_mobilization_needed"] = True
            predicted_demand["early_warning_needed"] = True
        
        return {
            "predicted_action": int(predicted_action),
            "action_meaning": action_meaning,
            "action_preferences": preferences,
            "predicted_aid_demand": predicted_demand,
            "input_weather": weather_state,
            "agent_info": {
                "total_steps": self.total_steps,
                "episodes_completed": self.episodes_completed,
                "epsilon": self.epsilon,
            },
        }
    
    def save(self, path: str):
        self.q_network.save(path)
        
        meta_path = path.replace(".pt", "_meta.json").replace(".pth", "_meta.json")
        import json
        meta = {
            "state_dim": self.state_dim,
            "action_dim": self.action_dim,
            "total_steps": self.total_steps,
            "episodes_completed": self.episodes_completed,
            "epsilon": self.epsilon,
            "timestamp": datetime.now().isoformat(),
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    
    def load(self, path: str):
        self.q_network.load(path)
        
        meta_path = path.replace(".pt", "_meta.json").replace(".pth", "_meta.json")
        if os.path.exists(meta_path):
            import json
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
                self.total_steps = meta.get("total_steps", 0)
                self.episodes_completed = meta.get("episodes_completed", 0)
                self.epsilon = meta.get("epsilon", 1.0)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "agent_info": {
                "state_dimension": self.state_dim,
                "action_dimension": self.action_dim,
                "total_training_steps": self.total_steps,
                "episodes_completed": self.episodes_completed,
                "current_epsilon": self.epsilon,
            },
            "network_info": {
                "device": str(self.q_network.device) if PYTORCH_AVAILABLE else "numpy/cpu",
                "training_steps": self.q_network.training_steps,
            },
            "buffer_info": {
                "current_size": len(self.replay_buffer),
                "capacity": self.replay_buffer.buffer.maxlen,
            },
            "action_space": {
                "actions": [
                    {"id": k.value, "name": v}
                    for k, v in self.action_meanings.items()
                ],
            },
        }
