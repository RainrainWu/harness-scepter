#!/usr/bin/env bash
# Creates the ~/.claude-work symlinks that point into this repository.
# Safe to re-run: existing symlinks are replaced, real files and folders are never overwritten.
set -euo pipefail

repository_directory="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
work_configuration_directory="${HOME}/.claude-work"

create_symlink() {
  local target_path="$1"
  local link_path="$2"

  if [[ -e "${link_path}" && ! -L "${link_path}" ]]; then
    echo "error: ${link_path} exists and is not a symlink; move it aside and re-run" >&2
    exit 1
  fi
  if [[ ! -e "${target_path}" ]]; then
    echo "warning: ${target_path} does not exist yet; the link will resolve once it does" >&2
  fi

  ln -sfn "${target_path}" "${link_path}"
  echo "${link_path} -> ${target_path}"
}

mkdir -p "${work_configuration_directory}"
create_symlink "${repository_directory}/profile/CLAUDE.md" "${work_configuration_directory}/CLAUDE.md"
create_symlink "${repository_directory}/skills" "${work_configuration_directory}/skills"
create_symlink "${repository_directory}/agents" "${work_configuration_directory}/agents"

echo "Start bot sessions with CLAUDE_CONFIG_DIR=${work_configuration_directory}, so agents, skills and agent memory resolve under it."
