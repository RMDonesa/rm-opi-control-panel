// Tab groups: some tab bar buttons show more than one tab <div> at once.
// The tab divs keep their own ids (polling, CSS and permissions still use them);
// a group only decides which of them are shown together, in DOM order.
//   Power          = power meters (info-tab) + James Watt battery
//   Power controls = relays (on top) + Tuya devices
//   Settings       = settings + alerts + camera alarm + fan (sub-tabs: settings_subtabs.js)
// Old links such as #james-watt-tab or #tiny-tuya open their group.
(function () {
  var GROUPS = {
    'info-tab': ['info-tab', 'james-watt-tab'],
    'relay-control-tab': ['relay-control-tab', 'tiny-tuya'],
    'settings-tab': ['settings-tab', 'alerts-tab', 'cctv-alarm-settings', 'fan-settings']
  };
  var PRIMARY = {};
  Object.keys(GROUPS).forEach(function (p) {
    GROUPS[p].forEach(function (id) { PRIMARY[id] = p; });
  });

  function resolve(id) { return PRIMARY[id] || id; }
  function members(id) { var p = resolve(id); return GROUPS[p] || [p]; }

  // allowedFn(id) -> bool says whether this user may see one tab div.
  function visibleMembers(id, allowedFn) {
    var list = members(id);
    return typeof allowedFn === 'function' ? list.filter(allowedFn) : list;
  }
  function anyAllowed(id, allowedFn) { return visibleMembers(id, allowedFn).length > 0; }

  var api = { GROUPS: GROUPS, resolve: resolve, members: members,
              visibleMembers: visibleMembers, anyAllowed: anyAllowed };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof window !== 'undefined') window.TabGroups = api;
})();
