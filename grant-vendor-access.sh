#!/usr/bin/env bash
#
# grant-vendor-access.sh — create, inspect, or revoke third-party access to this
# AWS account. Run it in AWS CloudShell (as root/admin) or anywhere the AWS CLI
# is authenticated to the target account.
#
#   ./grant-vendor-access.sh billing            # billing read-only user (safe)
#   ./grant-vendor-access.sh role   <acct-id>   # cross-account role (preferred)
#   ./grant-vendor-access.sh admin              # AdministratorAccess user
#   ./grant-vendor-access.sh audit              # what the vendor user has done
#   ./grant-vendor-access.sh revoke <billing|admin|role>
#
set -euo pipefail

BILLING_STACK=CFS-billing-viewer
BILLING_USER=billing-viewer
ADMIN_STACK=CFS-adminuser
ADMIN_USER=ags-adminuser
ROLE_STACK=CFS-vendor-role

red()  { printf '\033[31m%s\033[0m\n' "$*"; }
grn()  { printf '\033[32m%s\033[0m\n' "$*"; }
ylw()  { printf '\033[33m%s\033[0m\n' "$*"; }
bold() { printf '\033[1m%s\033[0m\n' "$*"; }
die()  { red "ERROR: $*" >&2; exit 1; }

require_aws() {
  command -v aws >/dev/null || die "AWS CLI not found."
  ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null) \
    || die "No AWS credentials. In CloudShell this should just work; locally run 'aws configure sso'."
  CALLER=$(aws sts get-caller-identity --query Arn --output text)
  LOGIN_URL="https://${ACCOUNT_ID}.signin.aws.amazon.com/console"
}

# Show who we are and make the human confirm the account before we mutate it.
confirm_account() {
  echo
  bold "Target account : ${ACCOUNT_ID}"
  bold "Acting as      : ${CALLER}"
  echo
  read -r -p "Is ${ACCOUNT_ID} the correct account? [y/N] " ans
  [[ $(printf %s "$ans" | tr "A-Z" "a-z") == y ]] || die "Aborted."
}

wait_for_stack() {
  local stack=$1
  echo "Waiting for ${stack} ..."
  if ! aws cloudformation wait stack-create-complete --stack-name "$stack" 2>/dev/null; then
    red "Stack did not reach CREATE_COMPLETE. Recent events:"
    aws cloudformation describe-stack-events --stack-name "$stack" \
      --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`].[LogicalResourceId,ResourceStatusReason]' \
      --output table
    die "Stack creation failed."
  fi
}

print_creds() {
  local user=$1
  local password
  password=$(aws secretsmanager get-secret-value \
    --secret-id "${user}-console-password" --query SecretString --output text)
  echo
  grn "=============================================================="
  grn " Credentials — password must be changed on first login"
  grn "=============================================================="
  printf 'Login URL : %s\n' "$LOGIN_URL"
  printf 'Username  : %s\n' "$user"
  printf 'Password  : %s\n' "$password"
  grn "=============================================================="
  echo
  ylw "Send these via a password manager share link or one-time secret."
  ylw "Do NOT paste them into email, Slack, or WhatsApp."
  echo
  ylw "Now enable billing access for IAM users, or they will see Access Denied:"
  ylw "  Console top-right -> Account -> IAM user and role access to Billing"
  ylw "  Information -> Edit -> Activate -> Update"
}

# --- billing ---------------------------------------------------------------
# Scoped tighter than the vendor's template: billing-only instead of
# account-wide ReadOnlyAccess, plus a deny-everything-until-MFA guard.
cmd_billing() {
  confirm_account
  aws cloudformation describe-stacks --stack-name "$BILLING_STACK" >/dev/null 2>&1 \
    && die "Stack ${BILLING_STACK} already exists. Use 'revoke billing' first."

  local tpl; tpl=$(mktemp /tmp/billing-XXXXXX.yaml)
  cat > "$tpl" <<'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Description: IAM user with billing-only read access and enforced MFA.
Parameters:
  IamUserName: { Type: String, Default: billing-viewer }
Resources:
  ConsolePasswordSecret:
    Type: AWS::SecretsManager::Secret
    Properties:
      Name: !Sub "${IamUserName}-console-password"
      GenerateSecretString:
        PasswordLength: 20
        RequireEachIncludedType: true
        ExcludeCharacters: '"@/\'
  IamUser:
    Type: AWS::IAM::User
    Properties:
      UserName: !Ref IamUserName
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/IAMUserChangePassword
        - arn:aws:iam::aws:policy/AWSBillingReadOnlyAccess
      LoginProfile:
        Password: !Sub "{{resolve:secretsmanager:${ConsolePasswordSecret}::}}"
        PasswordResetRequired: true
  RequireMfaPolicy:
    Type: AWS::IAM::ManagedPolicy
    Properties:
      ManagedPolicyName: !Sub "${IamUserName}-require-mfa"
      Users: [ !Ref IamUser ]
      PolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Deny
            NotAction:
              - iam:CreateVirtualMFADevice
              - iam:EnableMFADevice
              - iam:ListMFADevices
              - iam:ListVirtualMFADevices
              - iam:ResyncMFADevice
              - iam:ChangePassword
              - iam:GetUser
              - sts:GetSessionToken
            Resource: '*'
            Condition:
              BoolIfExists: { aws:MultiFactorAuthPresent: 'false' }
EOF

  aws cloudformation create-stack --stack-name "$BILLING_STACK" \
    --template-body "file://${tpl}" --capabilities CAPABILITY_NAMED_IAM >/dev/null
  wait_for_stack "$BILLING_STACK"
  rm -f "$tpl"
  grn "Created ${BILLING_USER} (billing read-only, MFA required)."
  print_creds "$BILLING_USER"
}

# --- role (preferred for admin-level vendor access) ------------------------
cmd_role() {
  local vendor_acct=${1:-}
  [[ $vendor_acct =~ ^[0-9]{12}$ ]] || die "Usage: $0 role <vendor-12-digit-account-id>"
  confirm_account

  local external_id; external_id=$(openssl rand -hex 24)
  local tpl; tpl=$(mktemp /tmp/role-XXXXXX.yaml)
  cat > "$tpl" <<'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Description: Cross-account role for a third-party vendor.
Parameters:
  VendorAccountId: { Type: String, AllowedPattern: '^[0-9]{12}$' }
  ExternalId:      { Type: String, NoEcho: true, MinLength: 16 }
Resources:
  VendorRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: vendor-admin-role
      MaxSessionDuration: 3600
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Allow
            Principal: { AWS: !Sub "arn:aws:iam::${VendorAccountId}:root" }
            Action: sts:AssumeRole
            Condition:
              StringEquals: { sts:ExternalId: !Ref ExternalId }
              Bool: { aws:MultiFactorAuthPresent: 'true' }
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/AdministratorAccess
Outputs:
  RoleArn: { Value: !GetAtt VendorRole.Arn }
EOF

  aws cloudformation create-stack --stack-name "$ROLE_STACK" \
    --template-body "file://${tpl}" --capabilities CAPABILITY_NAMED_IAM \
    --parameters "ParameterKey=VendorAccountId,ParameterValue=${vendor_acct}" \
                 "ParameterKey=ExternalId,ParameterValue=${external_id}" >/dev/null
  wait_for_stack "$ROLE_STACK"
  rm -f "$tpl"

  local role_arn
  role_arn=$(aws cloudformation describe-stacks --stack-name "$ROLE_STACK" \
    --query 'Stacks[0].Outputs[?OutputKey==`RoleArn`].OutputValue' --output text)
  echo
  grn "=============================================================="
  printf 'Role ARN    : %s\n' "$role_arn"
  printf 'External ID : %s\n' "$external_id"
  grn "=============================================================="
  ylw "Send the External ID out-of-band (not in the same message as the ARN)."
  ylw "No password exists for this. Revoke instantly with: $0 revoke role"
}

# --- admin (deliberately awkward) ------------------------------------------
cmd_admin() {
  echo
  red "############################################################"
  red "#  AdministratorAccess — full control of account contents   #"
  red "############################################################"
  echo
  cat <<'WARN'
Before continuing, confirm ALL of the following:

  [ ] You phoned your vendor contact on a number you already had --
      NOT one taken from the message that sent you these instructions.
  [ ] They explained why read-only is insufficient for the work.
  [ ] CloudTrail is enabled in this account.
  [ ] You have a date on which this access will be revoked.

Note: once this user logs in they can mint their own access keys and
create further users. Deleting the stack later removes THIS user, but
not anything that user created in the meantime. Run '<script> audit'
before and after to compare.
WARN
  echo
  read -r -p "Type exactly: I VERIFIED THE REQUESTER BY PHONE > " ack
  [[ $ack == "I VERIFIED THE REQUESTER BY PHONE" ]] || die "Not confirmed. Nothing was created."

  require_aws; confirm_account
  aws cloudformation describe-stacks --stack-name "$ADMIN_STACK" >/dev/null 2>&1 \
    && die "Stack ${ADMIN_STACK} already exists."

  ylw "Snapshotting current IAM state so you can diff it later ..."
  cmd_audit > "/tmp/iam-before-$(date +%Y%m%d-%H%M%S).txt"

  aws cloudformation create-stack --stack-name "$ADMIN_STACK" \
    --template-url https://cf-template-iam-admin.s3.ap-south-1.amazonaws.com/cft-iam-admin.yaml \
    --capabilities CAPABILITY_NAMED_IAM >/dev/null
  wait_for_stack "$ADMIN_STACK"
  grn "Created ${ADMIN_USER} (AdministratorAccess)."
  print_creds "$ADMIN_USER"
  ylw "Enroll an MFA device on this user before the vendor uses it."
}

# --- audit -----------------------------------------------------------------
cmd_audit() {
  echo "=== IAM users ==="
  aws iam list-users --query 'Users[].[UserName,CreateDate]' --output table
  echo "=== Roles trusting an external AWS account ==="
  aws iam list-roles --query 'Roles[].[RoleName,CreateDate]' --output table
  echo "=== Access keys on vendor users ==="
  for u in "$ADMIN_USER" "$BILLING_USER"; do
    aws iam list-access-keys --user-name "$u" --output table 2>/dev/null \
      || echo "(no user ${u})"
  done
}

# --- revoke ----------------------------------------------------------------
cmd_revoke() {
  local what=${1:-}
  local stack
  case $what in
    billing) stack=$BILLING_STACK ;;
    admin)   stack=$ADMIN_STACK ;;
    role)    stack=$ROLE_STACK ;;
    *) die "Usage: $0 revoke <billing|admin|role>" ;;
  esac
  confirm_account
  read -r -p "Delete stack ${stack}? [y/N] " ans
  [[ $(printf %s "$ans" | tr "A-Z" "a-z") == y ]] || die "Aborted."
  aws cloudformation delete-stack --stack-name "$stack"
  aws cloudformation wait stack-delete-complete --stack-name "$stack"
  grn "Deleted ${stack}."
  if [[ $what == admin ]]; then
    echo
    ylw "Stack deleted, but check for anything that user left behind:"
    cmd_audit
  fi
}

case "${1:-}" in
  billing) require_aws; cmd_billing ;;
  role)    require_aws; cmd_role "${2:-}" ;;
  admin)   cmd_admin ;;
  audit)   require_aws; cmd_audit ;;
  revoke)  require_aws; cmd_revoke "${2:-}" ;;
  *)
    cat <<USAGE
Usage: $0 <command>

  billing            Create billing read-only user (safe; start here)
  role <acct-id>     Create cross-account admin role (preferred over 'admin')
  admin              Create AdministratorAccess user (requires confirmation)
  audit              List IAM users, roles, and vendor access keys
  revoke <billing|admin|role>

Run in AWS CloudShell as root/admin, or anywhere the AWS CLI is
authenticated to the target account.
USAGE
    exit 1 ;;
esac
