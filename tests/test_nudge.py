from nonebot.adapters.qq import Adapter
from nonebot.adapters.qq.event import C2CMessageCreateEvent, GroupMessageCreateEvent
from nonebot.adapters.qq.models import Dispatch


def create_nudge_event(to_is_you: bool = True) -> GroupMessageCreateEvent:
    data = {
        "id": "ROBOT1.0_xxxxxxxx",
        "content": "小华戳了戳你",
        "timestamp": "2026-12-24T21:53:39+08:00",
        "author": {
            "id": "MEMBER_OPENID",
            "username": "小华",
            "member_openid": "MEMBER_OPENID",
            "member_nickname": "小华",
            "union_openid": "USER_UNION_OPENID",
        },
        "group_openid": "GROUP_OPENID",
        "message_type": 104,
        "nudge": {
            "from": {
                "id": "MEMBER_OPENID",
                "username": "小华",
                "member_openid": "MEMBER_OPENID",
                "member_nickname": "小华",
                "union_openid": "USER_UNION_OPENID",
            },
            "to": {
                "id": "BOT_MEMBER_OPENID" if to_is_you else "OTHER_MEMBER_OPENID",
                "username": "机器人123" if to_is_you else "小刚",
                "bot": to_is_you,
                "member_openid": (
                    "BOT_MEMBER_OPENID" if to_is_you else "OTHER_MEMBER_OPENID"
                ),
                "is_you": to_is_you,
                "member_nickname": "机器人123" if to_is_you else "小刚",
                "union_openid": (
                    "BOT_UNION_OPENID" if to_is_you else "OTHER_UNION_OPENID"
                ),
            },
            "action": "戳一戳",
        },
        "union_group_openid": "GROUP_UNION_OPENID",
    }
    event = Adapter.payload_to_event(
        Dispatch(
            opcode=0,
            data=data,
            type="GROUP_MESSAGE_CREATE",
            id="GROUP_MESSAGE_CREATE:nudge",
        )
    )
    assert isinstance(event, GroupMessageCreateEvent)
    return event


def test_group_nudge_event_parses_nudge():
    event = create_nudge_event()

    assert event.message_type == 104
    assert event.group_id == "GROUP_OPENID"
    assert event.group_openid == "GROUP_OPENID"
    assert event.union_group_openid == "GROUP_UNION_OPENID"
    assert event.author.member_openid == "MEMBER_OPENID"
    assert event.author.member_role == "member"
    assert not event.author.bot

    assert event.nudge is not None
    assert event.nudge.from_user.member_openid == "MEMBER_OPENID"
    assert event.nudge.from_user.member_nickname == "小华"
    assert event.nudge.to.member_openid == "BOT_MEMBER_OPENID"
    assert event.nudge.to.is_you
    assert event.nudge.to.bot
    assert event.nudge.action == "戳一戳"


def test_group_nudge_event_to_me_follows_nudge_target():
    assert create_nudge_event(to_is_you=True).is_tome()
    assert not create_nudge_event(to_is_you=False).is_tome()


def create_c2c_nudge_event() -> C2CMessageCreateEvent:
    data = {
        "id": "ROBOT1.0_yyyyyyyy",
        "content": "小华戳了戳你",
        "timestamp": "2026-12-25T17:53:25+08:00",
        "author": {
            "id": "USER_OPENID",
            "username": "小华",
            "user_openid": "USER_OPENID",
            "union_openid": "USER_UNION_OPENID",
        },
        "message_type": 104,
        "nudge": {
            "from": {
                "id": "USER_OPENID",
                "username": "小华",
                "user_openid": "USER_OPENID",
                "union_openid": "USER_UNION_OPENID",
            },
            "to": {
                "id": "BOT_OPENID",
                "username": "机器人123",
                "user_openid": "BOT_OPENID",
                "union_openid": "BOT_UNION_OPENID",
            },
            "action": "戳一戳",
        },
    }
    event = Adapter.payload_to_event(
        Dispatch(
            opcode=0,
            data=data,
            type="C2C_MESSAGE_CREATE",
            id="C2C_MESSAGE_CREATE:nudge",
        )
    )
    assert isinstance(event, C2CMessageCreateEvent)
    return event


def test_c2c_nudge_event_parses_nudge():
    event = create_c2c_nudge_event()

    assert event.message_type == 104
    assert event.get_user_id() == "USER_OPENID"
    assert event.is_tome()

    assert event.nudge is not None
    assert event.nudge.from_user.user_openid == "USER_OPENID"
    assert event.nudge.from_user.member_openid is None
    assert event.nudge.to.user_openid == "BOT_OPENID"
    assert event.nudge.to.username == "机器人123"
    assert event.nudge.action == "戳一戳"
