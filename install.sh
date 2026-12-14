#!/usr/bin/env bash
# Installs this repository into ~/.claude-work.
# profile/CLAUDE.md and skills are symlinked. Agent definitions are rendered instead: they link their
# references by absolute path, which depends on this machine's home folder, so the repository writes
# that path as a placeholder. Each rendered agent links its references back to this repository.
# Safe to re-run, and re-run it after pulling a change to an agent definition. Real files and folders
# are never overwritten, except inside the agents folder this script manages.
set -euo pipefail

readonly HOME_PLACEHOLDER='{{CLAUDE_WORK_HOME}}'
readonly MANAGED_MARKER='.managed-by-install-sh'

repository_directory="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
work_configuration_directory="${HOME}/.claude-work"

main() {
  mkdir -p "${work_configuration_directory}"
  create_symlink "${repository_directory}/profile/CLAUDE.md" "${work_configuration_directory}/CLAUDE.md"
  create_symlink "${repository_directory}/skills" "${work_configuration_directory}/skills"
  install_agents "${work_configuration_directory}/agents"
  echo "Start bot sessions with CLAUDE_CONFIG_DIR=${work_configuration_directory}, so agents, skills and agent memory resolve under it."
}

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

install_agents() {
  local agents_directory="$1"
  local source_directory

  reset_managed_directory "${agents_directory}"
  for source_directory in "${repository_directory}"/agents/*/; do
    install_agent "${source_directory%/}" "${agents_directory}/$(basename "${source_directory}")"
  done
}

# Rebuilds the folder on every run, so an agent removed from the repository does not linger.
# Replaces the agents symlink that earlier versions of this script created.
reset_managed_directory() {
  local directory="$1"

  if [[ -L "${directory}" ]]; then
    rm "${directory}"
  elif [[ -e "${directory}" && ! -e "${directory}/${MANAGED_MARKER}" ]]; then
    echo "error: ${directory} exists and was not created by this script; move it aside and re-run" >&2
    exit 1
  fi
  rm -rf "${directory}"
  mkdir -p "${directory}"
  : > "${directory}/${MANAGED_MARKER}"
}

install_agent() {
  local source_directory="$1"
  local target_directory="$2"
  local name
  name="$(basename "${source_directory}")"

  mkdir -p "${target_directory}"
  render_home_placeholder < "${source_directory}/${name}.md" > "${target_directory}/${name}.md"
  ln -s "${source_directory}/references" "${target_directory}/references"
  echo "${target_directory}/${name}.md rendered from ${source_directory}/${name}.md"
}

# Copies standard input to standard output with every placeholder replaced by the work configuration
# directory. Splits on the literal placeholder rather than using sed or ${var//}, whose replacement
# text treats characters such as & and \ specially, so any home folder path is copied as written.
render_home_placeholder() {
  local line rendered

  while IFS= read -r line || [[ -n "${line}" ]]; do
    rendered=""
    while [[ "${line}" == *"${HOME_PLACEHOLDER}"* ]]; do
      rendered+="${line%%"${HOME_PLACEHOLDER}"*}${work_configuration_directory}"
      line="${line#*"${HOME_PLACEHOLDER}"}"
    done
    printf '%s%s\n' "${rendered}" "${line}"
  done
}

main "$@"
