from dataclasses import dataclass
from pathlib import Path


EDU_AFM_COMPONENT_IDENTIFIER = "cmp_edu_afm_001"


@dataclass(frozen=True)
class EduAfmArtifactPaths:
    workspace_root: Path

    component_directory: Path
    canonical_component_path: Path
    kinematic_component_path: Path
    simulation_ready_component_path: Path

    mechanical_review_path: Path
    mechanical_groups_path: Path
    reviewed_kinematic_specification_path: Path
    simulation_inertial_specification_path: Path

    runtime_validation_path: Path

    @classmethod
    def from_workspace_root(
        cls,
        workspace_root: Path,
    ) -> "EduAfmArtifactPaths":
        resolved_workspace_root = (
            workspace_root.expanduser().resolve()
        )

        component_directory = (
            resolved_workspace_root
            / "components"
            / EDU_AFM_COMPONENT_IDENTIFIER
        )

        mechanical_interpretation_directory = (
            component_directory
            / "mechanical_interpretation"
        )

        return cls(
            workspace_root=resolved_workspace_root,
            component_directory=component_directory,
            canonical_component_path=(
                component_directory
                / "component.json"
            ),
            kinematic_component_path=(
                component_directory
                / "component_kinematic.json"
            ),
            simulation_ready_component_path=(
                component_directory
                / "component_simulation_ready.json"
            ),
            mechanical_review_path=(
                mechanical_interpretation_directory
                / "mechanical_review.json"
            ),
            mechanical_groups_path=(
                mechanical_interpretation_directory
                / "mechanical_groups.json"
            ),
            reviewed_kinematic_specification_path=(
                mechanical_interpretation_directory
                / "reviewed_kinematic_specification.json"
            ),
            simulation_inertial_specification_path=(
                mechanical_interpretation_directory
                / "simulation_inertial_specification.json"
            ),
            runtime_validation_path=(
                component_directory
                / "mujoco_articulated"
                / "runtime_validation.json"
            ),
        )

    def required_artifacts_exist(
        self,
    ) -> bool:
        return all(
            artifact_path.is_file()
            for artifact_path in (
                self.canonical_component_path,
                self.kinematic_component_path,
                self.simulation_ready_component_path,
                self.mechanical_review_path,
                self.mechanical_groups_path,
                self.reviewed_kinematic_specification_path,
                self.simulation_inertial_specification_path,
                self.runtime_validation_path,
            )
        )