import sys
import types
from pathlib import Path


event = types.ModuleType("endstone.event")
for name in [
    "ActorDeathEvent", "PacketReceiveEvent", "PacketSendEvent", "PlayerChatEvent", "PlayerCommandEvent",
    "PlayerDeathEvent", "PlayerInteractEvent", "PlayerItemConsumeEvent", "PlayerItemHeldEvent", "PlayerJoinEvent",
    "PlayerJumpEvent", "PlayerMoveEvent", "PlayerQuitEvent", "PlayerRespawnEvent"
]:
    setattr(event, name, type(name, (), {}))
event.event_handler = lambda fn: fn

plugin = types.ModuleType("endstone.plugin")
plugin.Plugin = type("Plugin", (), {})


class FormValue:
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs


form = types.ModuleType("endstone.form")
for name in [
    "ActionForm", "Button", "Divider", "Dropdown", "Header", "Label", "MessageForm", "ModalForm", "Slider",
    "StepSlider", "TextInput", "Toggle"
]:
    setattr(form, name, type(name, (FormValue,), {}))

endstone = types.ModuleType("endstone")
endstone.event = event
endstone.form = form
endstone.plugin = plugin
sys.modules["endstone"] = endstone
sys.modules["endstone.event"] = event
sys.modules["endstone.form"] = form
sys.modules["endstone.plugin"] = plugin

sys.path.insert(0, str(Path("scripts/endstone-packet-recorder/src").resolve()))
from endstone_packet_recorder.recorder import PacketRecorderPlugin


records = []
recorder = object.__new__(PacketRecorderPlugin)
recorder._scenario = {"id": "forms-smoke", "steps": []}
recorder._write = records.append

session = {"player": "OpBot", "step_index": 0}
step = {"id": "forms"}

action = recorder._build_scenario_form({
    "type": "action",
    "title": "Actions",
    "content": "Pick",
    "controls": [
        {"type": "header", "text": "Header"},
        {"type": "label", "text": "Label"},
        {"type": "divider"},
        {"type": "button", "text": "Path", "icon": "textures/items/apple"},
        {"text": "URL", "icon": "https://example.test/icon.png"}
    ]
}, 0, session, step)
assert action.__class__.__name__ == "ActionForm"
assert [value.__class__.__name__ for value in action.kwargs["buttons"]] == ["Header", "Label", "Divider", "Button", "Button"]
assert action.kwargs["buttons"][3].kwargs["icon"] == "textures/items/apple"
assert action.kwargs["buttons"][4].kwargs["icon"] == "https://example.test/icon.png"

player = types.SimpleNamespace(name="OpBot")
action.kwargs["buttons"][4].kwargs["on_click"](player)
action.kwargs["on_submit"](player, 1)
action.kwargs["on_close"](player)
assert [record["type"] for record in records] == ["scenario_form_button", "scenario_form_submit", "scenario_form_close"]
assert records[0]["button_id"] == 1
assert records[1]["response"] == 1

message = recorder._build_scenario_form({
    "type": "message",
    "title": "Confirm",
    "content": "Continue?",
    "button1": "Yes",
    "button2": "No"
}, 1, session, step)
assert message.__class__.__name__ == "MessageForm"
assert message.kwargs["button1"] == "Yes"
assert message.kwargs["button2"] == "No"

custom = recorder._build_scenario_form({
    "type": "custom",
    "title": "Everything",
    "icon": "textures/ui/icon_recipe_nature",
    "submitButton": "Save",
    "controls": [
        {"type": "header", "text": "Header"},
        {"type": "label", "text": "Label"},
        {"type": "divider"},
        {"type": "dropdown", "label": "Mode", "options": ["A", "B"], "defaultIndex": 1},
        {"type": "input", "label": "Name", "placeholder": "Steve", "defaultValue": "Alex"},
        {"type": "toggle", "label": "Enabled", "defaultValue": True},
        {"type": "slider", "label": "Volume", "min": 0, "max": 10, "step": 0.5, "defaultValue": 4.5},
        {"type": "step_slider", "label": "Size", "steps": ["S", "M", "L"], "defaultIndex": 2}
    ]
}, 2, session, step)
assert custom.__class__.__name__ == "ModalForm"
assert [value.__class__.__name__ for value in custom.kwargs["controls"]] == [
    "Header", "Label", "Divider", "Dropdown", "TextInput", "Toggle", "Slider", "StepSlider"
]
assert custom.kwargs["submit_button"] == "Save"
assert custom.kwargs["icon"] == "textures/ui/icon_recipe_nature"
custom.kwargs["on_submit"](player, '[null,null,null,0,"Player",false,7.5,1]')
assert records[-1]["response"] == [None, None, None, 0, "Player", False, 7.5, 1]


class Task:
    def cancel(self):
        pass


class Scheduler:
    def __init__(self):
        self.delays = []

    def run_task(self, owner, callback, delay=0, period=None):
        self.delays.append(delay)
        callback()
        return Task()


class Player:
    name = "OpBot"

    def __init__(self):
        self.forms = []
        self.close_count = 0

    def send_form(self, value):
        self.forms.append(value)
        return True

    def close_form(self):
        self.close_count += 1


live_player = Player()
scheduler = Scheduler()
recorder.server = types.SimpleNamespace(scheduler=scheduler, get_player=lambda name: live_player)
recorder.logger = types.SimpleNamespace(error=lambda message: None)
recorder._scheduled_command_tasks = []
records.clear()
recorder._schedule_step_forms(live_player, session, {
    "id": "scheduled",
    "form": {
        "type": "message",
        "title": "Scheduled",
        "delayTicks": 2,
        "closeAfterTicks": 3
    }
})
assert scheduler.delays == [2, 3]
assert len(live_player.forms) == 1
assert live_player.close_count == 1
assert [record["type"] for record in records] == [
    "scenario_form_scheduled", "scenario_form_sent", "scenario_form_forced_close"
]
