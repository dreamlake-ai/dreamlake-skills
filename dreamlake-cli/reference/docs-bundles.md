<!-- generated from https://docs.dreamlake.ai/bundles.md at 0.1.385 ac4a1d5a3; do not edit -->

# Bundles

A **Bundle** lets you share a simulation in one piece. It also lets you take
it apart. You can run the whole task or pick out a single object to use in
your own scene.

  In this live 3D simulation, a Franka Panda pours milk into a glass mug, adds one of three sugar cubes and returns the spoon to the plate after stirring. The agent selects the next action. The policy moves the arm and fingers. Choose Depth to overlay the simulated RealSense D435 stereo depth point cloud. You can drag the mug, pour milk by hand or switch to powdered sugar.

Open **Files** and select `entities/mug.glb`. You can copy the command
to download the mug on its own and see how to load it in Python or
three.js. Each part you can load by name is an **entry**.
The [coffee Bundle](https://dreamlake.ai/fortyfive/bundles/coffee-pick/v/8#bundle-readme)
includes the mug, the robot, the policy and the rest of the scene.

Select **Pour milk** to run one action. Drag the ruler to pause the simulation
and inspect a moment in the run. Switch to **Curves** to compare
the force on each finger with the force the robot requested. Open **Joints**
to see the arm angles, or enter `J4` in **Filter signals** to follow one
joint. Switch to **Timeline** to see the action at the same instant.

In **State**, set **Trial** to **Mug 12 cm right** and try again. The same
policy uses the new position to aim the pour.

[Continue through the spill and wipe](https://docs.dreamlake.ai/environments).

<a id="bundle-and-entry"></a>
<a id="a-bundle-is-a-unit-of-release"></a>
<a id="choose-your-next-step"></a>
<a id="filter-the-bundle-catalog-development-preview"></a>
<a id="add-an-entry-to-your-project"></a>
<a id="add-an-existing-bundle-to-a-workspace"></a>
<a id="read-an-entry-ref"></a>
<a id="restore-a-checkout"></a>
<a id="upgrade-an-entry"></a>
<a id="refs-and-the-lock-file"></a>
<a id="lock"></a>
<a id="delivery-by-prefix"></a>
<a id="pull"></a>
<a id="author-a-bundle"></a>
<a id="keep-assets-and-tasks-in-a-bundle"></a>
<a id="declare-the-files-and-dependencies"></a>
<a id="manifests-are-json"></a>
<a id="manifests"></a>
<a id="uses-prefixes"></a>
<a id="compose-the-scene"></a>
<a id="compose-with-bundle-entries"></a>
<a id="use-an-entry-in-a-scene-stack"></a>
<a id="push-and-inspect"></a>
<a id="push"></a>
<a id="check-declarations"></a>
<a id="check-and-publish"></a>
<a id="versions"></a>
<a id="displayed-version"></a>
<a id="publish-an-update"></a>
<a id="update-entries-in-a-shared-bundle"></a>
<a id="test-a-local-bundle-without-changing-the-lock"></a>
<a id="bundle-a-learning-task"></a>
<a id="browse-in-the-app"></a>
<a id="search-in-one-bundle"></a>
<a id="built-in-agent"></a>
<a id="find-simulation-assets"></a>
<a id="refer-to-a-bundle-in-memos-and-chats"></a>
<a id="bundle-lifecycle"></a>
<a id="reference-and-migration"></a>

[Load an entry](https://docs.dreamlake.ai/bundles/use) · [Find an asset](https://docs.dreamlake.ai/bundles/find-assets) · [Publish a Bundle](https://docs.dreamlake.ai/bundles/publish) · [Compose a scene](https://docs.dreamlake.ai/bundles/cookbook)
