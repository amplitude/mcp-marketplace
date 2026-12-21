# Copy tracking plan to projects: import, review, and finish

Steps 6-8 of the `copy-tracking-plan-to-projects` workflow. Use them only
after the step 5 confirmation gate in SKILL.md. Step numbers and the
`run_amp` constraints refer to SKILL.md.

6. **Import to each target project branch**
   - Import one target at a time, in order; wait for each result before the
     next. For each target, call:
     - `command: ["tracking-plan", "import"]`
     - `flags.project = <target_project_id>`
     - `flags.branch-name = <target_branch_name>`
     - `flags.csv = <merged_csv_text>`
   - Handle responses by run_amp result. A failure can come back as a tool
     error that still carries a run_amp result (`ok: false`, an `exitCode`,
     and `stderr` JSON with `error.http_status`); classify it by that
     status.
     - **success:** `ok: true` and `exitCode: 0`; record `body.data.branch_name`,
       `body.data.branch_id`, and `body.data.breakdown`. `event_properties`
       counts distinct properties, not event-property links: a property on two
       events counts once. A change to one event's override of a property
       (for example its `Property Required`) counts under `events.updated`,
       not `event_properties`. A property that only comes through a
       property group may be counted nowhere (not in `event_properties` or
       `template_properties`). Check links and values in step 7, not here.
       If any `removed` count in `breakdown` is above 0, import no further
       targets and report it. The counts may not include sources, tags or
       property-group links removed from existing events; step 7 checks
       those. Import does not unlink properties the target's event has but
       the CSV lacks; they stay.
       If every `breakdown` count is 0, say the branch was created with no
       changes (the target already matches) and suggest deleting it in step 8.
     - **409 conflict:** `ok: false`, `exitCode: 1`, and `stderr` JSON contains
       `error.http_status: 409`; import no further targets. A branch with the
       planned name was created after step 2 checked; it is not from this run,
       so never offer to delete it, even though the message says `Import
       branch name conflict`. Ask the user for a new branch name strategy.
     - **connection scope:** a tool error (not a run_amp result) that says
       the token scope is insufficient. Do not retry. Import no further
       targets. Tell the user their MCP connection is read-only and must be
       reconnected with write access; this is not a project permission, and
       an org admin role does not fix it.
     - **403 forbidden:** `stderr` contains `error.http_status: 403`, or the
       error says the user lacks permission on the project. Do not retry.
       Import no further targets. Tell the user they need the **Update
       Tracking Plan** permission on that target (or org admin) and that an
       org admin can grant it.
     - **422 unprocessable:** `error.http_status: 422`. Import no further
       targets. Report `error.detail` and `error.hint` verbatim. Import
       writes as it goes, so a branch named in the message holds part of
       the CSV. Known causes: a property group's property already directly
       on the event, and an owner it cannot resolve (step 3 checks both),
       which leave a partial branch; and a malformed row ("Invalid Record
       Length"), which is rejected before any branch is created and may
       have no `hint`.
     - **any other failure or tool error:** import no further targets. Report
       `stderr`, or the tool error message, verbatim.
   - After any failure other than a 409 or a connection-scope error, read
     that target's `workspace` and check for a branch with the planned
     name. If there is one, this run created it and it is **partial**:
     say so, review it in step 7, and in step 8 offer only Delete or Leave,
     never Merge. If not, say nothing was created on that target.
   - Run steps 7-8 for every branch this run created, whether its import
     succeeded or failed partway. If no branch was created, skip steps 7-8.

7. **Review each imported branch**
   - Never approve, and do not merge during review (merging is only a step 8
     choice). Do not open a branch review or refresh the
     branch. Do not re-export from target branches.
   - Do not pass `detail` or `detailFor` to `branch_changes`: per-field
     detail needs an open branch review, which a fresh import branch never
     has, so it always comes back `detailUnavailable`. The reads below give
     the field values instead. `branch_changes` may also return a review
     checklist or suggest starting a review or refreshing the branch;
     ignore those.
   - **Per target, these reads** with `get_amp_taxonomy`, all with
     `projectId = <target_project_id>`:
     - `action: "branch_changes"`, `branchName = <target_branch_name>`,
     - `action: "events"`, `branchName = <target_branch_name>`,
       `eventTypes` = the selected events, `fields` =
       `["name", "displayName", "description", "category", "tags",
       "sources", "owner"]` (a field absent from a row is not set),
     - one `action: "properties"` call **per selected event**, with
       `propertyType: "event"`, `branchName = <target_branch_name>`,
       `eventType = <event>`, `names` = the properties in that event's block
       of the merged CSV plus the properties of every property group the
       block links (`Event Property Group` rows); an event that only links a
       group has no property rows of its own. `fields` = `["name", "type",
       "isRequired", "isOverridden",
       "enumValues", "constValue", "regex", "isArrayType", "isHidden"]`.
       If an event has more than 100 properties, split `names` into batches
       of 100, as in step 3. If the event has no properties in the CSV, skip
       this read (`names` cannot be empty). Always pass `eventType`: without it the read
       returns the plan-wide
       definition and misses event-level overrides, which is where the
       import writes an event's own `Property Required` and similar values.
     In all-events mode and CSV mode, run the events read (with `eventTypes`
     in batches of 100) and the per-event properties reads only for the events
     `branch_changes` marks **Added** or **Updated**. Report the count of
     the other events as unchanged by the import and not re-read. On a
     partial branch, unmarked events may simply not have been reached:
     say so instead of calling them unchanged.
     If `branch_changes` marks any entity **Updated**, repeat the events read
     and the per-event properties reads on the target's main (omit
     `branchName`), limited to those entities, for their before values. An
     event-level property change shows only on its event, as **Updated**
     with `propertyChangeCount` above 0 and no entry under `properties`; treat
     such an event's properties as Updated too. `propertyChangeCount`
     counts direct properties only, not those that come through a group.
   - For each **Updated** event, also read its properties on the branch and
     on main with `eventType` and no `names`, and compare the two lists:
     any property on main that is gone from the branch was unlinked.
   - **Branch vs main.**
     - From `branch_changes`, for each selected event, its properties, and
       its property groups (listed under `templates`), report whether it was
       **Added** (new to
       the target) or **Updated** (existed on the target's main and was
       changed).
     - For each **Updated** event or property, report the fields that differ
       between the main read and the branch read. Call out any source, tag or
       property-group link that main has and the branch lost.
     - No read returns a property group's own fields, so for a group marked
       **Updated** report only that it changed. Its effect is checked through
       its properties on each linking event (the per-event reads above, and
       on main for before values). Point the user to Amplitude Data for the
       group itself.
     - Report anything outside that expected set as unexpected. Relay the
       `comparison` field: if it is `"2-way"`, such an entry may be a change
       made on main after the branch was cut rather than an import side
       effect; say so. If it is `"3-way"`, also report any `conflicts`.
   - **Branch vs source.** For each selected event, compare the branch reads
     with that event's rows in the merged CSV (the export, or the file in CSV
     mode), counting the property
     rows of every `Property Group` block the event links as its own:
     - the event's display name, description, category and tags, and its
       sources (a CSV source the target does not have is expected to be
       missing; say so),
     - each property's event links, `type`, `isRequired` (`Property Value
       Type`, `Property Required`), and, where the CSV sets them, enum
       values, const value, regex, `isArrayType` and `isHidden`,
     - a property listed in the CSV but missing from the event on the branch
       (returned in the per-event read's `missing` list).
     Min/max lengths and values, number-is-integer, property descriptions
     and categories, event activity and hidden flags are not compared here;
     if the CSV sets any, say they were not verified. Expected differences:
     a property whose CSV description differs per event may come back with
     `isOverridden: true`, and an `[Amplitude] …` event may get its name as
     a display name when the CSV cell is blank.
   - If `get_amp_taxonomy` is unavailable or any of these calls fails, do not
     substitute exports. Report the import `breakdown` counts from step 6,
     state which part of the branch review was skipped, and point the user to
     review the branch in Amplitude Data.

8. **Merge, delete or leave each branch**
   - Ask the user what to do with each branch this run created. They may
     choose differently per target (a partial branch from a failed import
     gets only Delete or Leave):
     - **Merge**: apply the branch to the target's main. Merging also removes
       the branch.
     - **Delete**: abort the sync for that target and discard the branch.
     - **Leave**: stop here and keep the branch for review in Amplitude Data.
   - Act only on branches created in this run, and only on an explicit
     choice. If the user does not answer, leave every branch in place.
   - **Merge** uses `manage_amp_branches` with `action: "merge_branch"`,
     `projectId`, `branchName`. It is two-step:
     - Call once without `confirmed`. The preview returns `changeCount` and a
       warning. If `changeCount` differs from the step 7 `branch_changes`
       count, or the preview says the branch needs approval or cannot merge,
       do not confirm; tell the user and leave the branch.
     - Show the preview and remind the user that a merge is permanent and
       cannot be undone. On their explicit go-ahead, call again with
       `confirmed: true`.
     - Then read the target's main with `get_amp_taxonomy` (omit
       `branchName`): `action: "events"` for the selected events and one
       `action: "properties"` call per selected event with `eventType`, as in
       step 7 (in all-events and CSV mode, for the same events step 7
       read). Confirm
       the synced events and properties are on main. Report any that are
       missing.
   - **Delete** uses `manage_amp_branches` with `action: "delete_branch"`,
     `projectId`, `branchName`. It is also two-step: call once, relay its
     warning, then call again with `confirmed: true` after the user's
     explicit go-ahead. Then read the target's `workspace` and confirm the
     branch is gone.
