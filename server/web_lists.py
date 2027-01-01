"""Named filters live in the device policy. Agents only need the selected rules."""
import secrets

from familytime import rules


def split_policy(policy):
    # Stable ID lets a dashboard edit a legacy policy before its first write.
    active = policy.pop("active_list", "default")
    lists = policy.pop("web_lists", None)
    if lists is None:
        lists = {active: {"name": "Default", "mode": policy["mode"], "domains": policy["domains"]}}
    return active, lists


def change_list(lists, active, body):
    action = body["action"]
    key = body.get("list_id")
    if key is not None and (not isinstance(key, str) or key not in lists):
        raise ValueError("Unknown website list.")
    if action in ("activate_list", "delete_list"):
        if key is None:
            raise ValueError("Choose a website list.")
        item = lists[key]
        if action == "delete_list":
            if key == active:
                raise ValueError("Activate another list before deleting this one.")
            del lists[key]
            return active, f"Deleted {item['mode']} · {item['name']}"
        return key, f"Activated {item['mode']} · {item['name']}"

    values = rules.web(body)
    mode = values["mode"]
    if action == "web":
        # Older dashboards save and apply in one step. Keep the opposite mode.
        key = active if lists[active]["mode"] == mode else "legacy-" + mode
        name = lists[key]["name"] if key in lists else "Imported " + mode
        active = key
    else:
        name = body.get("name")
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60:
            raise ValueError("Use a list name of 1–60 characters.")
        name = name.strip()
        if key is None:
            key = secrets.token_hex(8)
        elif lists[key]["mode"] != mode:
            raise ValueError("Create a new list to change the filter type.")
    if any(k != key and v["mode"] == mode and v["name"].casefold() == name.casefold()
           for k, v in lists.items()):
        raise ValueError("A list with this name already exists in this mode.")
    lists[key] = {"name": name, **values}
    return active, f"Saved {mode} · {name}"
