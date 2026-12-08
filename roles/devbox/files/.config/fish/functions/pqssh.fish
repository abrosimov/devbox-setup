# Apple's ssh (OpenSSH 10.2) cannot use the hybrid post-quantum key from
# `make ssh-hybrid-keygen`, so this runs Homebrew's unlinked ssh with that key
# alone. Apple-only options such as UseKeychain in ~/.ssh/config are fatal to
# Homebrew's ssh unless ignored.
function pqssh --wraps ssh --description "ssh with the hybrid post-quantum key (Homebrew OpenSSH). Usage: pqssh <host> [<args>]"
    set -l ssh_bin /opt/homebrew/opt/openssh/bin/ssh
    set -l key ~/.ssh/id_mldsa44_ed25519

    if not test -x $ssh_bin
        echo "pqssh: $ssh_bin not found; run make personal" >&2
        return 1
    end
    if not test -f $key
        echo "pqssh: $key not found; run make ssh-hybrid-keygen" >&2
        return 1
    end

    $ssh_bin -o IgnoreUnknown=UseKeychain -o IdentitiesOnly=yes -i $key $argv
end
