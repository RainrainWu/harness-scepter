#!/usr/bin/env bash
# Installs this repository into ~/.claude-work.
# profile/CLAUDE.md and skills are symlinked. Agent definitions are rendered instead: they link their
# references by absolute path, which depends on this machine's home folder, so the repository writes
# that path as a placeholder. Each rendered agent links its references and assets back to this repository.
# Safe to re-run, and re-run it after pulling a change to an agent definition. Real files and folders
# are never overwritten; in the agents folder it replaces only the agents it installed itself.
set -euo pipefail

readonly HOME_PLACEHOLDER='{{CLAUDE_WORK_HOME}}'
readonly MANAGED_MARKER='.managed-by-install-sh'

repository_directory="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
work_configuration_directory="${HOME}/.claude-work"
staging_directory=""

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

# Renders every agent and runs every check before touching the installed agents, so a failed render
# or check leaves them as they were.
install_agents() {
  local agents_directory="$1"

  refuse_unmanaged_agents_directory "${agents_directory}"
  staging_directory="$(mktemp -d "${work_configuration_directory}/.agents-staging.XXXXXX")"
  trap 'rm -rf "${staging_directory}"' EXIT
  render_agents_into "${staging_directory}"
  refuse_to_replace_agents_it_did_not_install "${agents_directory}"
  prepare_agents_directory "${agents_directory}"
  remove_previously_installed_agents "${agents_directory}"
  move_staged_agents_into "${agents_directory}"
}

refuse_unmanaged_agents_directory() {
  local directory="$1"

  if [[ -L "${directory}" || ! -e "${directory}" ]]; then
    return 0
  fi
  if [[ -d "${directory}" && -f "${directory}/${MANAGED_MARKER}" && ! -L "${directory}/${MANAGED_MARKER}" ]]; then
    return 0
  fi
  echo "error: ${directory} exists and was not created by this script; move it aside and re-run" >&2
  exit 1
}

render_agents_into() {
  local target_directory="$1"
  local source_directory name

  for source_directory in "${repository_directory}"/agents/*/; do
    source_directory="${source_directory%/}"
    name="$(basename "${source_directory}")"
    # Folders starting with _ hold shared material, not an agent; the checker skips them too.
    if [[ "${name}" == _* ]]; then
      continue
    fi
    if [[ ! -f "${source_directory}/${name}.md" ]]; then
      echo "warning: skipping ${source_directory}, which has no ${name}.md" >&2
      continue
    fi
    render_agent "${source_directory}" "${target_directory}/${name}"
  done
}

render_agent() {
  local source_directory="$1"
  local target_directory="$2"
  local name
  name="$(basename "${source_directory}")"

  mkdir -p "${target_directory}"
  render_home_placeholder < "${source_directory}/${name}.md" > "${target_directory}/${name}.md"
  local folder
  for folder in references assets; do
    if [[ -d "${source_directory}/${folder}" ]]; then
      ln -s "${source_directory}/${folder}" "${target_directory}/${folder}"
    fi
  done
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

# A user's own agent can share a name with one the repository adds later, as a folder or as the
# single <name>.md file that /agents creates; it is never replaced or shadowed.
refuse_to_replace_agents_it_did_not_install() {
  local directory="$1"
  local name entry

  if [[ -L "${directory}" || ! -d "${directory}" ]]; then
    return 0
  fi
  for name in $(staged_agent_names); do
    if grep -qxF -- "${name}" "${directory}/${MANAGED_MARKER}"; then
      continue
    fi
    for entry in "${directory}/${name}" "${directory}/${name}.md"; do
      if [[ -e "${entry}" || -L "${entry}" ]]; then
        echo "error: ${entry} was not installed by this script, and the repository has an agent named ${name}; move it aside and re-run" >&2
        exit 1
      fi
    done
  done
}

# Agent names are lowercase letters and hyphens, so a plain word list carries them safely.
staged_agent_names() {
  local staged

  for staged in "${staging_directory}"/*/; do
    staged="${staged%/}"
    if [[ -d "${staged}" ]]; then
      basename "${staged}"
    fi
  done
}

# Replaces the agents symlink that earlier versions of this script created.
prepare_agents_directory() {
  local directory="$1"

  if [[ -L "${directory}" ]]; then
    rm "${directory}"
  fi
  mkdir -p "${directory}"
  touch "${directory}/${MANAGED_MARKER}"
}

# The marker lists the agents this script installed, so anything else in the folder is left alone.
remove_previously_installed_agents() {
  local directory="$1"
  local name

  while IFS= read -r name || [[ -n "${name}" ]]; do
    if is_plain_folder_name "${name}"; then
      rm -rf "${directory:?}/${name}"
    fi
  done < "${directory}/${MANAGED_MARKER}"
  : > "${directory}/${MANAGED_MARKER}"
}

is_plain_folder_name() {
  [[ -n "$1" && "$1" != */* && "$1" != .* ]]
}

move_staged_agents_into() {
  local directory="$1"
  local name

  for name in $(staged_agent_names); do
    mv "${staging_directory}/${name}" "${directory}/${name}"
    printf '%s\n' "${name}" >> "${directory}/${MANAGED_MARKER}"
    echo "${directory}/${name}/${name}.md rendered from ${repository_directory}/agents/${name}/${name}.md"
  done
}

main "$@"
