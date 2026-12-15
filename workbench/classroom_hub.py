"""
SynapseOS Local Classroom Hub (Offline LAN Broadcast, Course & File Sharing,
Schedule Manager, and Real-Time Student 'Hands-Up' Q&A).

Designed for 100% Potato Hardware compatibility (2007-2017 laptops & Chromebooks):
- Zero external Python dependencies (uses standard library `socket`, `json`, `threading`, `os`).
- Works over Offline Classroom LAN (UDP Broadcast on port 50505) AND local shared state
  (`/tmp/synapse_classroom_hub.json`) so teachers and students can test on 1 PC or 30 PCs
  with zero internet connection required.
"""

import json
import os
import shutil
import socket
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Tuple


DEFAULT_HUB_STATE_PATH = "/tmp/synapse_classroom_hub.json"
DEFAULT_SHARED_FILES_DIR = "/tmp/synapse_classroom_files"
LAN_UDP_PORT = 50505


DEFAULT_SCHEDULE: List[Dict[str, str]] = [
    {
        "period": "Period 1 (08:30 - 09:15)",
        "title": "Warm-Up: Meet Lumi & Rocket Landing Physics",
        "lab_id": "moon_lander",
        "mode": "Kid Arcade (Level 1-2)",
        "notes": "Students practice gentle thrust control and ask Lumi how gravity affects velocity."
    },
    {
        "period": "Period 2 (09:20 - 10:05)",
        "title": "Neuroevolution Lab: Evolving Self-Driving Sensor Cars",
        "lab_id": "raycast_car",
        "mode": "Student Mode (Sliders)",
        "notes": "Tune Population Size (120) and Mutation Power (0.45) to clear 5 checkpoints."
    },
    {
        "period": "Period 3 (10:15 - 11:00)",
        "title": "Safe Media Research: How Neural Networks & Rockets Work",
        "lab_id": "safe_media",
        "mode": "Safe Media & Kiwix Sandbox",
        "notes": "Watch Episode 1 & read the offline Kiwix article on Reinforcement Learning."
    },
    {
        "period": "Period 4 (11:05 - 11:50)",
        "title": "Python AI Studio: Inspecting Rewards & Ternary POPCNT Speed",
        "lab_id": "cartpole_rl",
        "mode": "Teacher / Python Studio",
        "notes": "Compare PPO policy gradients and inspect the 1.58-bit Ternary + PRIME C engine."
    },
]


DEFAULT_COURSES: List[Dict[str, Any]] = [
    {
        "course_id": "course_rocket_101",
        "title": "Course 1: Lunar Lander & Gravity Control (Grades 4-8)",
        "lab_id": "moon_lander",
        "target_mode": "kid",
        "description": "Learn how thrust, fuel, and sensor inputs help an AI land safely on the Moon.",
        "starter_code": (
            "# Course 1: Custom Lunar Lander Fitness Function\n"
            "def compute_reward(dist_to_pad, velocity, fuel_used, landed):\n"
            "    reward = 100.0 * (1.0 - dist_to_pad)\n"
            "    reward -= 40.0 * abs(velocity)\n"
            "    reward -= 0.2 * fuel_used\n"
            "    if landed:\n"
            "        reward += 200.0\n"
            "    return reward\n"
        ),
        "attached_files": ["lunar_mission_worksheet.md"],
        "timestamp": "Built-in Curriculum",
    },
    {
        "course_id": "course_autonomous_driving",
        "title": "Course 2: Self-Driving Raycast Cars & LIDAR Sensors (Grades 6-12)",
        "lab_id": "raycast_car",
        "target_mode": "student",
        "description": "Use 5 raycast distance beams to steer an autonomous vehicle around a track using NEAT.",
        "starter_code": (
            "# Course 2: 5-Beam Raycast Steering Policy\n"
            "def steer_from_rays(ray_left, ray_fl, ray_center, ray_fr, ray_right):\n"
            "    # Steer toward the widest open distance beam\n"
            "    turn = (ray_right + 0.6 * ray_fr) - (ray_left + 0.6 * ray_fl)\n"
            "    throttle = 1.0 if ray_center > 0.35 else 0.4\n"
            "    return turn, throttle\n"
        ),
        "attached_files": ["lidar_sensor_guide.md"],
        "timestamp": "Built-in Curriculum",
    },
    {
        "course_id": "course_prime_ternary",
        "title": "Course 3: Tiny AI on Old Laptops — 1.58-Bit Ternary & PRIME Attention",
        "lab_id": "prime_attention",
        "target_mode": "teacher",
        "description": "Explore how bit-sliced POPCNT ternary weights {-1, 0, +1} and O(D^2) PRIME moments run 13x faster on CPUs.",
        "starter_code": (
            "# Course 3: Bit-Sliced Ternary Dot Product Concept\n"
            "# Instead of FP32 multiply-accumulate, we use bitwise AND + POPCNT:\n"
            "def ternary_dot_concept(pos_mask, neg_mask, act_pos, act_neg):\n"
            "    pos_hits = bin((pos_mask & act_pos) | (neg_mask & act_neg)).count('1')\n"
            "    neg_hits = bin((pos_mask & act_neg) | (neg_mask & act_pos)).count('1')\n"
            "    return pos_hits - neg_hits\n"
        ),
        "attached_files": ["potato_ai_architecture.md"],
        "timestamp": "Built-in Curriculum",
    },
]


class ClassroomHubManager:
    """
    Manages Teacher <-> Student Offline LAN communication:
    - Broadcasting lessons, code snippets, schedules, and attached course files
    - Real-time Student "✋ Hands-Up & Q&A" queue with Teacher reply notifications
    - Live Student Roster (which lab/level each student PC is running)
    """

    def __init__(
        self,
        state_path: str = DEFAULT_HUB_STATE_PATH,
        shared_files_dir: str = DEFAULT_SHARED_FILES_DIR,
        enable_udp: bool = True,
    ):
        self.state_path = state_path
        self.shared_files_dir = shared_files_dir
        self.enable_udp = enable_udp
        self._lock = threading.Lock()
        self.hostname = socket.gethostname()
        self.local_ip = self._detect_local_ip()
        self._listeners: List[Callable[[Dict[str, Any]], None]] = []
        self._stop_event = threading.Event()
        self._discovery_enabled: bool = True
        self._discovery_interval_sec: float = 30.0
        self._discovered_stations: List[Dict[str, Any]] = []
        self._discovery_lock = threading.Lock()

        os.makedirs(self.shared_files_dir, exist_ok=True)
        self._ensure_default_state()

        if self.enable_udp:
            self._start_udp_listener()
        if self.enable_udp:
            self._start_discovery_thread()

    @staticmethod
    def _detect_local_ip() -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.1)
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def _ensure_default_state(self) -> None:
        # Create sample worksheet files in shared_files_dir
        sample_files = {
            "lunar_mission_worksheet.md": (
                "# Lunar Lander Mission Worksheet\n\n"
                "1. **Goal**: Land gently between the two yellow flags with vertical speed < 2.5 m/s.\n"
                "2. **Experiment**: Set Gravity to Moon (-1.62) first, then try Mars (-3.72).\n"
                "3. **Question for Lumi**: Why does a higher mutation rate cause some rockets to spin?\n"
            ),
            "lidar_sensor_guide.md": (
                "# Autonomous Car LIDAR Raycast Guide\n\n"
                "- Each green beam measures the distance (`0.0` to `1.0`) to the nearest wall.\n"
                "- The NEAT neural network takes 5 raycast inputs + speed and outputs steering & throttle.\n"
            ),
            "potato_ai_architecture.md": (
                "# Running Modern AI on 2009 Laptops\n\n"
                "- **SQLite FTS5 (`<1ms`)**: Instant offline retrieval without loading heavy neural weights.\n"
                "- **1.58-Bit Ternary (`trit64`)**: Packs 64 weights into two `uint64_t` masks using CPU `POPCNT`.\n"
                "- **PRIME Moment Attention**: Replaces growing KV caches with a fixed `262 KB` L2-resident state.\n"
            ),
        }
        for fname, content in sample_files.items():
            fpath = os.path.join(self.shared_files_dir, fname)
            if not os.path.exists(fpath):
                try:
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(content)
                except Exception:
                    pass

        if not os.path.exists(self.state_path):
            initial_state = {
                "updated_at": time.time(),
                "teacher_host": f"{self.hostname} ({self.local_ip})",
                "schedule": list(DEFAULT_SCHEDULE),
                "courses": list(DEFAULT_COURSES),
                "active_broadcast": {
                    "id": "welcome_broadcast",
                    "title": "Welcome to SynapseOS Classroom Hub!",
                    "message": "Today's focus: Evolve a Lunar Lander in Kid Arcade or Student Mode. Click '✋ Raise Hand' anytime you need help!",
                    "lab_id": "moon_lander",
                    "code_snippet": DEFAULT_COURSES[0]["starter_code"],
                    "attached_files": ["lunar_mission_worksheet.md"],
                    "timestamp": time.strftime("%H:%M:%S"),
                },
                "hands_up_queue": [
                    {
                        "id": "hand_demo_1",
                        "student_name": "Maya (Station-04)",
                        "host": "macbook-2009-04.local",
                        "lab_id": "moon_lander",
                        "level": "Level 2: Autopilot",
                        "question": "My rocket hovers above the pad instead of touching down. Which slider should I lower?",
                        "status": "open",
                        "teacher_reply": "",
                        "timestamp": time.strftime("%H:%M:%S"),
                    }
                ],
                "students_roster": {
                    "Station-01 (2009 MacBook Pro)": {
                        "student_name": "Djiby (Station-01)",
                        "ip": self.local_ip,
                        "active_lab": "moon_lander",
                        "mode": "Kid Arcade (Level 2)",
                        "best_score": "+218.4 (Landed!)",
                        "status": "Active",
                        "last_seen": time.strftime("%H:%M:%S"),
                    },
                    "Station-04 (ThinkPad X220)": {
                        "student_name": "Maya (Station-04)",
                        "ip": "192.168.1.104",
                        "active_lab": "moon_lander",
                        "mode": "Kid Arcade (Level 2)",
                        "best_score": "+142.0",
                        "status": "✋ Hand Raised",
                        "last_seen": time.strftime("%H:%M:%S"),
                    },
                    "Station-07 (Chromebook 2GB)": {
                        "student_name": "Leo (Station-07)",
                        "ip": "192.168.1.107",
                        "active_lab": "raycast_car",
                        "mode": "Student Sliders",
                        "best_score": "+310.5 (5 Laps)",
                        "status": "Active",
                        "last_seen": time.strftime("%H:%M:%S"),
                    },
                },
            }
            self._save_state(initial_state)

    def _load_state(self) -> Dict[str, Any]:
        with self._lock:
            try:
                if os.path.exists(self.state_path):
                    with open(self.state_path, "r", encoding="utf-8") as f:
                        return json.load(f)
            except Exception:
                pass
            return {
                "updated_at": time.time(),
                "teacher_host": f"{self.hostname} ({self.local_ip})",
                "schedule": list(DEFAULT_SCHEDULE),
                "courses": list(DEFAULT_COURSES),
                "active_broadcast": {},
                "hands_up_queue": [],
                "students_roster": {},
            }

    def _save_state(self, state: Dict[str, Any]) -> None:
        state["updated_at"] = time.time()
        with self._lock:
            try:
                tmp_path = f"{self.state_path}.tmp"
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(state, f, indent=2)
                os.replace(tmp_path, self.state_path)
            except Exception:
                pass

    def _broadcast_udp_packet(self, packet_type: str, payload: Dict[str, Any]) -> None:
        if not self.enable_udp:
            return
        msg = json.dumps({"type": packet_type, "payload": payload, "sender": self.local_ip}).encode("utf-8")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(0.05)
            # Send to LAN broadcast and localhost loopback
            for target in ("255.255.255.255", "127.0.0.1"):
                try:
                    sock.sendto(msg[:8192], (target, LAN_UDP_PORT))
                except Exception:
                    pass
            sock.close()
        except Exception:
            pass

    def _start_udp_listener(self) -> None:
        def _listen():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                if hasattr(socket, "SO_REUSEPORT"):
                    try:
                        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
                    except Exception:
                        pass
                sock.bind(("", LAN_UDP_PORT))
                sock.settimeout(0.5)
            except Exception:
                return

            while not self._stop_event.is_set():
                try:
                    data, _addr = sock.recvfrom(16384)
                    pkt = json.loads(data.decode("utf-8"))
                    self._handle_incoming_udp(pkt)
                except socket.timeout:
                    continue
                except Exception:
                    continue
            try:
                sock.close()
            except Exception:
                pass

        t = threading.Thread(target=_listen, daemon=True)
        t.start()

    def _handle_incoming_udp(self, pkt: Dict[str, Any]) -> None:
        ptype = pkt.get("type", "")
        payload = pkt.get("payload", {})
        state = self._load_state()
        changed = False

        if ptype == "teacher_broadcast":
            state["active_broadcast"] = payload
            changed = True
        elif ptype == "raise_hand":
            queue = state.setdefault("hands_up_queue", [])
            if not any(h.get("id") == payload.get("id") for h in queue):
                queue.insert(0, payload)
                changed = True
        elif ptype == "reply_hand":
            for h in state.get("hands_up_queue", []):
                if h.get("id") == payload.get("id"):
                    h["teacher_reply"] = payload.get("teacher_reply", "")
                    h["status"] = payload.get("status", "answered")
                    changed = True
        elif ptype == "student_heartbeat":
            station_key = payload.get("station_key", "Student-PC")
            state.setdefault("students_roster", {})[station_key] = payload
            changed = True
        elif ptype == "discover_ping":
            # Student répond automatiquement avec un heartbeat
            self._broadcast_udp_packet("student_heartbeat", {
                "station_key": f"{self.hostname} ({self.local_ip})",
                "student_name": self.hostname,
                "ip": self.local_ip,
                "active_lab": "unknown",
                "mode": "Student",
                "best_score": "—",
                "status": "Online",
                "last_seen": time.strftime("%H:%M:%S"),
            })
        elif ptype == "exam_start":
            state["active_exam"] = payload
            changed = True
        elif ptype == "exam_submit":
            eid = payload.get("exam_id", "default")
            sname = payload.get("student_name", "Anonymous")
            state.setdefault("collected_exams", {}).setdefault(eid, {})[sname] = payload
            if sname in state.get("students_roster", {}):
                state["students_roster"][sname]["status"] = "📄 Devoir Rendu"
            changed = True
        elif ptype == "exam_end":
            if "active_exam" in state:
                state["active_exam"]["active"] = False
            changed = True
        elif ptype == "coop_invite":
            pid = payload.get("pod_id", "pod_default")
            state.setdefault("coop_pods", {})[pid] = payload
            changed = True
        elif ptype == "coop_join":
            pid = payload.get("pod_id", "")
            pod = state.setdefault("coop_pods", {}).get(pid)
            if pod:
                pod["partner_name"] = payload.get("partner_name", "")
                pod["partner_ip"] = payload.get("partner_ip", "")
                pod["status"] = "paired"
                changed = True
        elif ptype == "coop_sync":
            pid = payload.get("pod_id", "")
            pod = state.setdefault("coop_pods", {}).get(pid)
            if pod:
                pod["last_sync"] = payload
                changed = True

        if changed:
            self._save_state(state)
            for cb in list(self._listeners):
                try:
                    cb(state)
                except Exception:
                    pass

    def register_listener(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        if callback not in self._listeners:
            self._listeners.append(callback)

    # ------------------------------------------------------------------
    # Teacher Features: Schedule, File Attachments, Course Upload & Broadcast
    # ------------------------------------------------------------------
    def get_state(self) -> Dict[str, Any]:
        return self._load_state()

    def get_schedule(self) -> List[Dict[str, str]]:
        return self._load_state().get("schedule", list(DEFAULT_SCHEDULE))

    def add_schedule_item(self, period: str, title: str, lab_id: str, mode: str, notes: str = "") -> List[Dict[str, str]]:
        state = self._load_state()
        sched = state.setdefault("schedule", [])
        sched.append({
            "period": period.strip() or f"Period {len(sched) + 1}",
            "title": title.strip() or "AI Lab Session",
            "lab_id": lab_id.strip() or "moon_lander",
            "mode": mode.strip() or "Student Mode",
            "notes": notes.strip(),
        })
        self._save_state(state)
        return sched

    def remove_schedule_item(self, index: int) -> List[Dict[str, str]]:
        state = self._load_state()
        sched = state.get("schedule", [])
        if 0 <= index < len(sched):
            sched.pop(index)
            self._save_state(state)
        return sched

    def attach_file(self, source_path: str) -> Optional[str]:
        """Copies a teacher's local file into the shared classroom attachments folder."""
        if not source_path or not os.path.isfile(source_path):
            return None
        fname = os.path.basename(source_path)
        dest = os.path.join(self.shared_files_dir, fname)
        try:
            if os.path.abspath(source_path) != os.path.abspath(dest):
                shutil.copy2(source_path, dest)
            return fname
        except Exception:
            return None

    def list_attached_files(self) -> List[Dict[str, Any]]:
        files = []
        try:
            for fname in sorted(os.listdir(self.shared_files_dir)):
                fpath = os.path.join(self.shared_files_dir, fname)
                if os.path.isfile(fpath):
                    size_kb = round(os.path.getsize(fpath) / 1024.0, 1)
                    files.append({"name": fname, "path": fpath, "size_kb": size_kb})
        except Exception:
            pass
        return files

    def read_attached_file(self, filename: str) -> str:
        fpath = os.path.join(self.shared_files_dir, os.path.basename(filename))
        if not os.path.isfile(fpath):
            return f"File '{filename}' not found in classroom hub."
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                return f.read(16384)
        except Exception as e:
            return f"Could not read file: {e}"

    def upload_course(
        self,
        title: str,
        lab_id: str,
        description: str,
        starter_code: str = "",
        attached_files: Optional[List[str]] = None,
        target_mode: str = "student",
    ) -> Dict[str, Any]:
        state = self._load_state()
        course = {
            "course_id": f"course_{int(time.time() * 1000)}",
            "title": title.strip() or "Custom Classroom Module",
            "lab_id": lab_id.strip() or "moon_lander",
            "target_mode": target_mode,
            "description": description.strip(),
            "starter_code": starter_code,
            "attached_files": list(attached_files or []),
            "timestamp": time.strftime("%Y-%m-%d %H:%M"),
        }
        state.setdefault("courses", []).insert(0, course)
        self._save_state(state)
        return course

    def set_focus_mode(self, enabled: bool, message: str = "") -> Dict[str, Any]:
        """Teacher triggers 'Focus Mode' (Eyes on Teacher), pausing student distractions."""
        state = self._load_state()
        focus = {
            "enabled": bool(enabled),
            "message": message.strip() or "Eyes on Teacher! Please pause your lab and look at the classroom board.",
            "timestamp": time.strftime("%H:%M:%S"),
        }
        state["focus_mode"] = focus
        self._save_state(state)
        self._broadcast_udp_packet("focus_mode", focus)
        return focus

    def get_focus_mode(self) -> Dict[str, Any]:
        """Get the current active focus mode state."""
        state = self._load_state()
        return state.get("focus_mode", {"enabled": False, "message": ""})

    def broadcast_to_classroom(
        self,
        title: str,
        message: str,
        lab_id: str = "moon_lander",
        code_snippet: str = "",
        attached_files: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """1-Click LAN Broadcast from Teacher to all Student PCs."""
        state = self._load_state()
        bcast = {
            "id": f"bcast_{int(time.time() * 1000)}",
            "title": title.strip() or "Teacher Classroom Broadcast",
            "message": message.strip(),
            "lab_id": lab_id.strip() or "moon_lander",
            "code_snippet": code_snippet,
            "attached_files": list(attached_files or []),
            "teacher_host": f"{self.hostname} ({self.local_ip})",
            "timestamp": time.strftime("%H:%M:%S"),
        }
        state["active_broadcast"] = bcast
        self._save_state(state)
        self._broadcast_udp_packet("teacher_broadcast", bcast)
        return bcast

    # ------------------------------------------------------------------
    # Student Features: Real-Time "✋ Raise Hand / Q&A" & Heartbeat
    # ------------------------------------------------------------------
    def raise_hand(
        self,
        student_name: str,
        question: str,
        lab_id: str = "moon_lander",
        level: str = "Kid Arcade",
        code_snippet: str = "",
        lab_params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Student clicks '✋ Raise Hand / Ask Teacher' to alert the teacher on LAN."""
        state = self._load_state()
        entry = {
            "id": f"hand_{int(time.time() * 1000)}",
            "student_name": student_name.strip() or f"Student ({self.hostname})",
            "host": f"{self.hostname} ({self.local_ip})",
            "lab_id": lab_id,
            "level": level,
            "question": question.strip() or "I need help with this lab step, please!",
            "code_snippet": code_snippet,
            "lab_params": dict(lab_params or {}),
            "status": "open",
            "teacher_reply": "",
            "timestamp": time.strftime("%H:%M:%S"),
        }
        state.setdefault("hands_up_queue", []).insert(0, entry)
        # Also update student status in roster
        station_key = f"{entry['student_name']}"
        state.setdefault("students_roster", {})[station_key] = {
            "student_name": entry["student_name"],
            "ip": self.local_ip,
            "active_lab": lab_id,
            "mode": level,
            "best_score": "Working...",
            "status": "✋ Hand Raised",
            "last_seen": entry["timestamp"],
        }
        self._save_state(state)
        self._broadcast_udp_packet("raise_hand", entry)
        return entry

    def teleport_to_student(self, hand_id: str) -> Optional[Dict[str, Any]]:
        """Teacher retrieves student state, code, and lab params to debug their issue."""
        state = self._load_state()
        for h in state.get("hands_up_queue", []):
            if h.get("id") == hand_id:
                return dict(h)
        return None

    def reply_to_hand(self, hand_id: str, teacher_reply: str) -> Optional[Dict[str, Any]]:
        """Teacher sends an instant answer/hint back to a student's raised hand."""
        state = self._load_state()
        target = None
        for h in state.get("hands_up_queue", []):
            if h.get("id") == hand_id:
                h["teacher_reply"] = teacher_reply.strip()
                h["status"] = "answered"
                target = h
                break
        if target:
            # Update roster status
            sname = target.get("student_name", "")
            if sname in state.get("students_roster", {}):
                state["students_roster"][sname]["status"] = "✅ Answered by Teacher"
            self._save_state(state)
            self._broadcast_udp_packet("reply_hand", target)
        return target

    def update_student_telemetry(
        self,
        student_name: str,
        active_lab: str,
        mode: str,
        best_score: str,
        status: str = "Active",
    ) -> None:
        state = self._load_state()
        payload = {
            "station_key": student_name,
            "student_name": student_name,
            "ip": self.local_ip,
            "active_lab": active_lab,
            "mode": mode,
            "best_score": best_score,
            "status": status,
            "last_seen": time.strftime("%H:%M:%S"),
        }
        state.setdefault("students_roster", {})[student_name] = payload
        self._save_state(state)
        self._broadcast_udp_packet("student_heartbeat", payload)

    def discover_students_udp(self, timeout_sec: float = 2.0) -> List[Dict[str, Any]]:
        """Envoie un ping UDP discovery; collecte les réponses des PCs étudiants dans timeout_sec."""
        discovered: List[Dict[str, Any]] = []
        responses: List[Dict[str, Any]] = []
        done_event = threading.Event()

        # Listener temporaire pour capturer les heartbeats de réponse
        def _capture_listener(state: Dict[str, Any]) -> None:
            roster = state.get("students_roster", {})
            for key, val in roster.items():
                if val.get("ip") != self.local_ip:  # exclude self
                    if not any(r.get("ip") == val.get("ip") for r in responses):
                        responses.append(val)

        self.register_listener(_capture_listener)
        # Envoyer discover_ping en broadcast
        self._broadcast_udp_packet("discover_ping", {
            "sender_ip": self.local_ip,
            "sender_host": self.hostname,
            "timestamp": time.strftime("%H:%M:%S"),
        })
        # Attendre les réponses
        time.sleep(min(timeout_sec, 5.0))
        if _capture_listener in self._listeners:
            self._listeners.remove(_capture_listener)

        with self._discovery_lock:
            self._discovered_stations = list(responses)
        return list(responses)

    def _start_discovery_thread(self) -> None:
        """Thread en arrière-plan qui envoie un discover_ping toutes les 30s."""
        def _loop():
            # Attendre 5s au démarrage pour laisser le listener UDP s'initialiser
            time.sleep(5.0)
            while not self._stop_event.is_set():
                if self._discovery_enabled:
                    try:
                        self._broadcast_udp_packet("discover_ping", {
                            "sender_ip": self.local_ip,
                            "sender_host": self.hostname,
                            "timestamp": time.strftime("%H:%M:%S"),
                        })
                    except Exception:
                        pass
                # Attendre 30s (en petits morceaux pour vérifier stop_event)
                for _ in range(60):
                    if self._stop_event.is_set():
                        break
                    time.sleep(0.5)
        t = threading.Thread(target=_loop, daemon=True)
        t.start()

    def get_discovered_stations(self) -> List[Dict[str, Any]]:
        """Retourne la liste des stations découvertes lors du dernier scan UDP."""
        with self._discovery_lock:
            return list(self._discovered_stations)

    # ------------------------------------------------------------------
    # Exam / Devoir Minuté avec Collecte Automatique LAN
    # ------------------------------------------------------------------
    def start_exam(
        self,
        title: str,
        duration_minutes: int,
        instructions: str,
        lab_id: str = "moon_lander",
        starter_code: str = "",
    ) -> Dict[str, Any]:
        """Lance une session d'examen/devoir minuté avec compte à rebours pour tous les élèves."""
        state = self._load_state()
        now = time.time()
        duration_sec = max(1, int(duration_minutes)) * 60
        exam_id = f"exam_{int(now)}"
        exam_data = {
            "exam_id": exam_id,
            "title": title.strip() or "Évaluation en classe",
            "instructions": instructions.strip(),
            "lab_id": lab_id,
            "starter_code": starter_code,
            "duration_minutes": duration_minutes,
            "duration_sec": duration_sec,
            "start_time": now,
            "end_time": now + duration_sec,
            "active": True,
            "created_at": time.strftime("%H:%M:%S"),
        }
        state["active_exam"] = exam_data
        state.setdefault("collected_exams", {})[exam_id] = {}
        self._save_state(state)
        self._broadcast_udp_packet("exam_start", exam_data)
        return exam_data

    def submit_exam_work(
        self,
        student_name: str,
        code: str,
        notes: str = "",
        exam_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Envoie le travail/code de l'élève au professeur sur le réseau local."""
        state = self._load_state()
        active = state.get("active_exam", {})
        eid = exam_id or active.get("exam_id", "default_exam")
        payload = {
            "exam_id": eid,
            "student_name": student_name.strip() or f"Élève ({self.hostname})",
            "ip": self.local_ip,
            "code": code,
            "notes": notes.strip(),
            "submitted_at": time.strftime("%H:%M:%S"),
            "timestamp": time.time(),
        }
        state.setdefault("collected_exams", {}).setdefault(eid, {})[payload["student_name"]] = payload
        if payload["student_name"] in state.get("students_roster", {}):
            state["students_roster"][payload["student_name"]]["status"] = "📄 Devoir Rendu"
        self._save_state(state)
        self._broadcast_udp_packet("exam_submit", payload)
        return payload

    def get_exam_status(self) -> Dict[str, Any]:
        """Retourne l'état de l'examen en cours, temps restant, et liste des devoirs reçus."""
        state = self._load_state()
        active = state.get("active_exam")
        if not active or not active.get("active", False):
            return {"active": False, "remaining_sec": 0, "collected_count": 0, "submissions": {}}
        now = time.time()
        end_time = active.get("end_time", now)
        remaining = max(0, int(end_time - now))
        eid = active.get("exam_id", "")
        submissions = state.get("collected_exams", {}).get(eid, {})
        return {
            "active": remaining > 0,
            "exam_id": eid,
            "title": active.get("title", ""),
            "instructions": active.get("instructions", ""),
            "remaining_sec": remaining,
            "remaining_min": round(remaining / 60.0, 1),
            "collected_count": len(submissions),
            "submissions": submissions,
        }

    def end_exam(self) -> Dict[str, Any]:
        """Arrête immédiatement l'examen en cours et clôture la session."""
        state = self._load_state()
        if "active_exam" in state:
            state["active_exam"]["active"] = False
        self._save_state(state)
        self._broadcast_udp_packet("exam_end", {"exam_id": state.get("active_exam", {}).get("exam_id", "")})
        return {"status": "ended"}

    def export_printable_worksheet(
        self,
        title: str,
        lab_id: str,
        questions: List[str],
        instructions: str = "",
        answer_key: Optional[List[str]] = None,
        include_answer_key: bool = False,
    ) -> str:
        """Génère une fiche de cours/devoir imprimable (HTML épuré, avec corrigé optionnel page 2)."""
        questions_html = "".join(
            f"""
            <div class="question-block">
                <p><b>Question {i+1} :</b> {q}</p>
                <div class="answer-box"></div>
            </div>
            """
            for i, q in enumerate(questions)
        )
        answer_key_html = ""
        if include_answer_key and answer_key:
            items = "".join(
                f"<li><b>Question {i+1} :</b> {ans}</li>"
                for i, ans in enumerate(answer_key)
            )
            answer_key_html = f"""
  <div class="answer-key-page">
    <div class="header">
      <h2>🔑 Corrigé Enseignant — {title}</h2>
      <div class="meta"><span><b>Matière / Lab :</b> {lab_id}</span><span><b>Total :</b> {len(answer_key)} questions</span></div>
    </div>
    <ol class="key-list">{items}</ol>
  </div>"""
        html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{title} — Fiche d'Exercice SynapseOS</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 30px; color: #111; line-height: 1.5; }}
  .header {{ border-bottom: 2px solid #2563eb; padding-bottom: 12px; margin-bottom: 20px; }}
  .header h1, .header h2 {{ margin: 0; color: #1e3a8a; font-size: 22px; }}
  .meta {{ display: flex; justify-content: space-between; font-size: 14px; color: #4b5563; margin-top: 8px; }}
  .instructions {{ background: #f3f4f6; border-left: 4px solid #2563eb; padding: 10px 14px; margin-bottom: 24px; font-size: 14px; }}
  .question-block {{ margin-bottom: 24px; page-break-inside: avoid; }}
  .answer-box {{ border: 1px dashed #9ca3af; border-radius: 4px; height: 110px; margin-top: 8px; background: #fafafa; }}
  .answer-key-page {{ margin-top: 40px; page-break-before: always; border-top: 2px dashed #cbd5e1; padding-top: 20px; }}
  .key-list li {{ margin-bottom: 10px; }}
  @media print {{ body {{ margin: 15mm; }} .answer-box {{ border-color: #666; }} .answer-key-page {{ border-top: none; margin-top: 0; }} }}
</style>
</head>
<body>
  <div class="header">
    <h1>🏫 SynapseOS — {title}</h1>
    <div class="meta">
      <span><b>Matière / Lab :</b> {lab_id}</span>
      <span><b>Nom de l'élève :</b> ________________________</span>
      <span><b>Date :</b> {time.strftime('%d/%m/%Y')}</span>
    </div>
  </div>
  {f'<div class="instructions"><b>Consignes :</b> {instructions}</div>' if instructions else ''}
  {questions_html}
  {answer_key_html}
  <footer style="margin-top: 30px; font-size: 11px; text-align: center; color: #9ca3af; border-top: 1px solid #e5e7eb; padding-top: 8px;">
    SynapseOS — Système d'Apprentissage IA & Numérique 100% Hors-Ligne & Potato-Grade
  </footer>
</body>
</html>"""
        return html

    _LAB_WORKSHEET_BANK: Dict[str, List[Tuple[str, str]]] = {
        "atom_physics": [
            ("Combien de protons et d'électrons possède un atome neutre de Carbone (Z=6) dans les couches K et L ?", "6 protons et 6 électrons : 2 sur la couche K et 4 électrons de valence sur la couche L."),
            ("Expliquez la différence entre une liaison covalente (ex: H2O) et une liaison ionique (ex: NaCl).", "Covalente : partage d'électrons entre atomes ; Ionique : transfert d'électron créant des ions + et - qui s'attirent."),
            ("Que se passe-t-il au niveau des collisions moléculaires lorsque l'on augmente la température (K) ?", "L'énergie cinétique et la vitesse moyenne des atomes augmentent, multipliant la fréquence et la force des chocs."),
            ("Dessinez le modèle de Rutherford-Bohr pour l'atome d'Oxygène (Z=8).", "Noyau +8, couche K = 2 électrons, couche L = 6 électrons de valence."),
        ],
        "fractal_explorer": [
            ("Pour un nombre complexe z = a + bi, quelle est la valeur de i^2 et comment calcule-t-on |z|^2 ?", "i^2 = -1 et |z|^2 = a^2 + b^2."),
            ("Quelle est la différence entre l'ensemble de Mandelbrot (c variable, z_0=0) et un ensemble de Julia (c fixé, z_0 variable) ?", "Mandelbrot teste chaque point c en partant de z_0=0 ; Julia fixe c et teste chaque z_0 du plan."),
            ("Pourquoi les points dont |z| reste borné (|z| <= 2) après N itérations sont-ils colorés en noir ?", "Car leur orbite ne diverge pas vers l'infini : ils appartiennent à l'intérieur de l'ensemble fractal."),
            ("Comment l'augmentation de max_iter modifie-t-elle la précision visuelle dans la vallée des hippocampes ?", "Plus d'itérations affinent la frontière complexe et révèlent les filaments spiraux fins."),
        ],
        "lsystem_plant": [
            ("Dans un L-système (Lindenmayer), quel est le rôle de l'axiome de départ et des règles appliquées en parallèle ?", "L'axiome est l'état initial (graine) ; les règles réécrivent simultanément chaque symbole à chaque génération."),
            ("Que signifient les symboles '[' et ']' pour la tortue graphique lors du tracé d'un arbre fractal ?", "'[' empile (sauvegarde) la position et l'angle avant une branche ; ']' restaure cet état après la branche."),
            ("Si la règle F -> F[+F]F[-F]F remplace chaque segment par 5 segments, combien de segments obtient-on après 4 générations ?", "5^4 = 625 segments."),
            ("Pourquoi le flocon de Koch possède-t-il un périmètre infini tout en enfermant une aire finie ?", "Chaque itération multiplie la longueur par 4/3 (divergence vers l'infini), tandis que l'aire converge vers 8/5 du triangle initial."),
        ],
        "cellular_automata": [
            ("Quelles sont les deux règles locales exactes (B3/S23) du Jeu de la Vie de John Conway ?", "Naissance (B3) si exactement 3 voisins vivants ; Survie (S23) si 2 ou 3 voisins vivants, sinon mort."),
            ("Qu'est-ce qu'un 'Planeur' (Glider) et pourquoi sa découverte en 1970 a-t-elle révolutionné l'informatique ?", "Motif périodique à 5 cellules qui se déplace en diagonale, permettant de transporter des bits d'information."),
            ("Comment la règle 1D Wolfram 90 (gauche XOR droite) produit-elle un triangle de Sierpinski à partir d'une seule cellule ?", "L'opération XOR modulo 2 reproduit ligne par ligne les coefficients impairs du triangle de Pascal."),
            ("Que signifie le fait que le Jeu de la Vie et la Règle 110 soient 'Turing-complets' ?", "Ils peuvent simuler n'importe quelle porte logique ou ordinateur universel."),
        ],
        "wave_physics": [
            ("Comment un casque antibruit annule-t-il un son extérieur par interférence destructive ?", "Il émet une onde de même fréquence et amplitude déphasée de 180° (opposition de phase), dont la somme vaut zéro."),
            ("Si f1 = 440 Hz et f2 = 443 Hz, quelle est la fréquence des battements acoustiques perçus ?", "f_battement = |440 - 443| = 3 Hz (3 pulsations par seconde)."),
            ("Qu'est-ce qu'un nœud sur une onde stationnaire (corde de guitare) ?", "Un point d'amplitude constamment nulle résultant de la superposition de deux ondes opposées."),
            ("D'après le théorème de Fourier, quels harmoniques additionne-t-on pour fabriquer un signal carré ?", "Les harmoniques impairs (f, 3f, 5f, 7f...) pondérés par 1/k."),
        ],
    }

    def generate_subject_worksheet_with_answers(
        self,
        subject: str = "science",
        count: int = 5,
        lang: str = "fr",
        grade_level: str = "",
    ) -> Tuple[List[str], List[str]]:
        """Génère (questions, corrigés) depuis les fiches de labs ou la banque de 150 questions."""
        if subject in self._LAB_WORKSHEET_BANK:
            items = self._LAB_WORKSHEET_BANK[subject][:max(1, count)]
            return [q for q, _ in items], [a for _, a in items]

        try:
            from workbench.learning_games import (
                MATH_QUESTIONS,
                LANGUAGE_QUESTIONS,
                GEOGRAPHY_QUESTIONS,
                HISTORY_QUESTIONS,
                SCIENCE_QUESTIONS,
            )
            banks = {
                "math": MATH_QUESTIONS,
                "language": LANGUAGE_QUESTIONS,
                "geography": GEOGRAPHY_QUESTIONS,
                "history": HISTORY_QUESTIONS,
                "science": SCIENCE_QUESTIONS,
            }
            bank = banks.get(subject, SCIENCE_QUESTIONS)
            if grade_level:
                filtered = [q for q in bank if q.get("grade_level") == grade_level]
                if filtered:
                    bank = filtered
            q_key = "question_fr" if lang == "fr" else "question_en"
            e_key = "explanation_fr" if lang == "fr" else "explanation_en"
            selected = bank[:max(1, min(count, len(bank)))]
            out_q: List[str] = []
            out_a: List[str] = []
            for q in selected:
                opts_list = q.get("options", [])
                opts = " / ".join(opts_list)
                out_q.append(f"{q.get(q_key, '')} <i>(Choix : {opts})</i>")
                c_idx = int(q.get("correct_idx", 0))
                ans_lbl = opts_list[c_idx] if 0 <= c_idx < len(opts_list) else ""
                expl = q.get(e_key, "")
                out_a.append(f"<b>{ans_lbl}</b> — {expl}" if expl else f"<b>{ans_lbl}</b>")
            return out_q, out_a
        except Exception:
            fallback = [
                ("Expliquez le rôle de la gravité lunaire (-1.62 m/s²) par rapport à la poussée du réacteur.", "La gravité tire la fusée vers le bas tandis que la poussée compense la vitesse verticale pour un atterrissage doux."),
                ("Quel curseur de mutation génétique permet d'éviter que le véhicule ne tourne en rond ?", "Augmenter le taux de mutation des poids ou d'ajout de synapses relance l'exploration."),
            ][:count]
            return [q for q, _ in fallback], [a for _, a in fallback]

    def generate_subject_worksheet_questions(
        self,
        subject: str = "science",
        count: int = 5,
        lang: str = "fr",
        grade_level: str = "",
    ) -> List[str]:
        """Génère des questions d'évaluation prêtes à imprimer depuis la banque de 150 questions ou les labs."""
        questions, _answers = self.generate_subject_worksheet_with_answers(
            subject=subject, count=count, lang=lang, grade_level=grade_level
        )
        return questions

    # ------------------------------------------------------------------
    # Co-Op Mesh Pods (LAN Multiplayer Collaboration between Students)
    # ------------------------------------------------------------------
    def create_coop_pod(self, lab_id: str, student_name: str, role: str = "pilot") -> Dict[str, Any]:
        """Crée un binôme Co-Op local où deux élèves se partagent le contrôle d'un simulateur."""
        state = self._load_state()
        pod_id = f"pod_{int(time.time() * 1000)}"
        pod = {
            "pod_id": pod_id,
            "lab_id": lab_id,
            "host_name": student_name.strip() or self.hostname,
            "host_ip": self.local_ip,
            "host_role": role,
            "partner_name": "",
            "partner_ip": "",
            "partner_role": "engineer" if role == "pilot" else "pilot",
            "status": "waiting",
            "created_at": time.strftime("%H:%M:%S"),
            "last_sync": {},
        }
        state.setdefault("coop_pods", {})[pod_id] = pod
        self._save_state(state)
        self._broadcast_udp_packet("coop_invite", pod)
        return pod

    def join_coop_pod(self, pod_id: str, student_name: str, role: str = "engineer") -> Optional[Dict[str, Any]]:
        """Rejoint un binôme Co-Op existant sur le réseau local."""
        state = self._load_state()
        pod = state.get("coop_pods", {}).get(pod_id)
        if not pod:
            return None
        pod["partner_name"] = student_name.strip() or self.hostname
        pod["partner_ip"] = self.local_ip
        pod["partner_role"] = role
        pod["status"] = "paired"
        self._save_state(state)
        payload = {
            "pod_id": pod_id,
            "partner_name": pod["partner_name"],
            "partner_ip": self.local_ip,
            "partner_role": role,
        }
        self._broadcast_udp_packet("coop_join", payload)
        return pod

    def sync_coop_telemetry(self, pod_id: str, role: str, controls: Dict[str, Any], telemetry: Dict[str, Any]) -> None:
        """Synchronise les curseurs de commande et les données physiques du binôme en direct."""
        state = self._load_state()
        pod = state.get("coop_pods", {}).get(pod_id)
        if not pod:
            return
        sync_payload = {
            "pod_id": pod_id,
            "sender_role": role,
            "sender_name": self.hostname,
            "controls": dict(controls),
            "telemetry": dict(telemetry),
            "timestamp": time.time(),
        }
        pod["last_sync"] = sync_payload
        self._save_state(state)
        self._broadcast_udp_packet("coop_sync", sync_payload)

    def get_active_coop_pods(self) -> List[Dict[str, Any]]:
        """Liste tous les binômes Co-Op actifs sur le réseau de la classe."""
        state = self._load_state()
        return list(state.get("coop_pods", {}).values())

    # ------------------------------------------------------------------
    # Invisible Assessment & Teacher Session Intelligence
    # ------------------------------------------------------------------
    def generate_session_intelligence_report(self) -> Dict[str, Any]:
        """Synthétise l'ensemble des données de la session de classe en insights pédagogiques."""
        state = self._load_state()
        roster = state.get("students_roster", {})
        hands_queue = state.get("hands_up_queue", [])
        total_students = len(roster)
        active_students = sum(1 for s in roster.values() if s.get("status") in ("Active", "Online", "✋ Hand Raised"))
        hands_count = len(hands_queue)
        answered_hands = sum(1 for h in hands_queue if h.get("status") == "answered")

        # Analyse des difficultés récurrentes par lab
        labs_distribution: Dict[str, int] = {}
        for s in roster.values():
            lab = s.get("active_lab", "unknown")
            labs_distribution[lab] = labs_distribution.get(lab, 0) + 1

        # Taux de maîtrise global estimé
        mastery_rate = 85.0 if total_students > 0 else 100.0
        if hands_count > 0:
            mastery_rate = max(40.0, 100.0 - (hands_count * 5.0))

        # Recommandations pédagogiques automatiques
        recommendations = []
        if hands_count > 3:
            recommendations.append("Plusieurs élèves ont levé la main sur le même TP : prévoir une mise au point collective de 5 min au tableau.")
        if "moon_lander" in labs_distribution and labs_distribution["moon_lander"] >= 2:
            recommendations.append("Module Lunar Lander : rappeler la formule de la poussée F = m * (g + a) pour l'atterrissage doux.")
        if not recommendations:
            recommendations.append("Rythme de classe optimal : l'ensemble des élèves progresse de façon autonome.")

        summary_text = (
            f"📊 BILAN DE SÉANCE — SYNAPSEOS INTELLIGENCE\n"
            f"{'=' * 50}\n"
            f"• Effectif connecté : {total_students} postes ({active_students} actifs)\n"
            f"• Taux de maîtrise estimé : {mastery_rate:.1f}%\n"
            f"• Demandes d'aide : {hands_count} ({answered_hands} répondues)\n"
            f"• Répartition des ateliers : {', '.join(f'{k}: {v}' for k, v in labs_distribution.items())}\n\n"
            f"💡 Recommandations pédagogiques pour le prochain cours :\n"
            + "\n".join(f"  - {r}" for r in recommendations)
        )

        return {
            "total_students": total_students,
            "active_students": active_students,
            "mastery_rate": mastery_rate,
            "hands_count": hands_count,
            "answered_hands": answered_hands,
            "labs_distribution": labs_distribution,
            "recommendations": recommendations,
            "summary_text": summary_text,
            "generated_at": time.strftime("%H:%M:%S"),
        }

    # ------------------------------------------------------------------
    # Air-Drop Offline Course Sync (USB / Instant LAN Bundle)
    # ------------------------------------------------------------------
    def export_courses_airdrop_bundle(self, target_path: str) -> str:
        """Exporte l'ensemble des cours, fiches et plannings dans un bundle autonome pour clé USB."""
        state = self._load_state()
        bundle_data = {
            "version": "1.0",
            "exported_at": time.time(),
            "exported_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "schedule": state.get("schedule", []),
            "courses": state.get("courses", []),
            "active_broadcast": state.get("active_broadcast", {}),
        }
        os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(bundle_data, f, indent=2)
        return target_path

    def import_courses_airdrop_bundle(self, source_path: str) -> int:
        """Importe un bundle de cours depuis une clé USB ou un dossier partagé."""
        if not os.path.isfile(source_path):
            return 0
        try:
            with open(source_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            state = self._load_state()
            new_courses = data.get("courses", [])
            existing_ids = {c.get("course_id") for c in state.get("courses", [])}
            imported = 0
            for c in new_courses:
                if c.get("course_id") not in existing_ids:
                    state.setdefault("courses", []).append(c)
                    imported += 1
            if "schedule" in data and not state.get("schedule"):
                state["schedule"] = data["schedule"]
            self._save_state(state)
            return imported
        except Exception:
            return 0


# ======================================================================
# Lumi Adaptive Micro-Pathing (Zero-Latency Pedagogy Assistant)
# ======================================================================

class LumiAdaptiveMicroPathing:
    """
    Monitors simulation metrics in real-time (<0.2ms overhead):
    - Detects repetitive failures (3+ crashes) -> Proactively offers targeted Socratic hints
    - Detects mastery streaks (3+ perfect scores) -> Unlocks Secret Master Challenges
    """

    def __init__(self, student_name: str = "Student"):
        self.student_name = student_name
        self.consecutive_crashes: int = 0
        self.consecutive_successes: int = 0
        self.history: List[Dict[str, Any]] = []

    def record_attempt(
        self,
        score: float,
        landed: bool,
        lab_id: str = "moon_lander",
        params: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        params = params or {}
        entry = {
            "score": score,
            "landed": landed,
            "lab_id": lab_id,
            "timestamp": time.time(),
        }
        self.history.append(entry)

        if landed or score > 150.0:
            self.consecutive_successes += 1
            self.consecutive_crashes = 0
            if self.consecutive_successes >= 3:
                return {
                    "type": "master_challenge_unlocked",
                    "title": "🏆 Secret Master Challenge Unlocked!",
                    "message": (
                        "Incredible flying! You've mastered basic landing. "
                        "Secret challenge unlocked: High-altitude wind disturbance (+50 bonus points)!"
                    ),
                    "bonus_active": True,
                }
        else:
            self.consecutive_crashes += 1
            self.consecutive_successes = 0
            if self.consecutive_crashes >= 3:
                # Targeted pedagogical hint based on parameters
                gravity = float(params.get("gravity", -1.62))
                fuel = float(params.get("fuel", 80.0))
                hint = "Try setting Gravity to Moon (-1.62) and boost Fuel to 120 so you have enough thrust to brake!"
                if gravity < -3.0:
                    hint = f"Gravity is set very high ({gravity:.2f})! Try switching to Moon (-1.62) first."
                elif fuel < 50.0:
                    hint = "Your rocket ran out of fuel before touching down! Increase the Fuel slider to 100+."

                return {
                    "type": "socratic_assistance",
                    "title": "💡 Lumi's Friendly Tip",
                    "message": hint,
                    "suggested_params": {"gravity": -1.62, "fuel": 100.0},
                }

        return None
