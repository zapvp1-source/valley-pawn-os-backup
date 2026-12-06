  // Fleet (leadership/owner): Mac Studio automation health, pushed by com.valleypawn.vortex-fleet as snapshot part "fleet".
  // Insert next to the other lead GET routes (e.g. just before `if (path === "ebay" && M === "GET")`), where `me` is the signed-in user.
  if (path === "fleet" && M === "GET") {
    needLead(me);
    return json((await snapshotGet(env, "fleet")) || {});
  }
