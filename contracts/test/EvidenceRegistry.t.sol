// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {SettlementTestBase} from "./SettlementTestBase.sol";
import {EvidenceRegistry} from "../src/EvidenceRegistry.sol";
import {AgreementRegistry} from "../src/AgreementRegistry.sol";
import {MilestoneEscrow} from "../src/MilestoneEscrow.sol";
import {ProtocolCodec} from "../src/ProtocolCodec.sol";

contract EvidenceRegistryTest is SettlementTestBase {
    function testSelfAnchorOperatorAndIdempotence() public {
        activate(ROOT);
        vm.prank(members[0]);
        evidence.anchor(project, M1, members[0], ROOT);
        EvidenceRegistry.Anchor memory first = evidence.getAnchor(project, M1, members[0], ROOT);
        vm.warp(block.timestamp + 10);
        vm.prank(operator);
        evidence.anchor(project, M1, members[0], ROOT);
        EvidenceRegistry.Anchor memory duplicate = evidence.getAnchor(project, M1, members[0], ROOT);
        require(
            first.recorded && duplicate.timestamp == first.timestamp
                && duplicate.submitter == members[0]
        );
        vm.prank(operator);
        evidence.anchor(project, M1, members[1], ROOT);
        require(evidence.isAnchored(project, M1, members[1], ROOT));
        require(!evidence.isAnchored(project, bytes32(uint256(2)), members[0], ROOT));
        require(!evidence.isAnchored(bytes32(uint256(2)), M1, members[0], ROOT));
        require(!evidence.isAnchored(project, M1, members[2], ROOT));
    }

    function testUnknownProjectInvalidScopeAndUnauthorizedAnchors() public {
        vm.expectRevert(EvidenceRegistry.InvalidScope.selector);
        evidence.anchor(project, M1, members[0], ROOT);
        activate(ROOT);
        vm.expectRevert(EvidenceRegistry.InvalidScope.selector);
        evidence.anchor(project, 0, members[0], ROOT);
        vm.expectRevert(EvidenceRegistry.InvalidScope.selector);
        evidence.anchor(project, M1, members[0], 0);
        vm.expectRevert(EvidenceRegistry.InvalidScope.selector);
        evidence.anchor(project, M1, client, ROOT);
        vm.prank(client);
        vm.expectRevert(EvidenceRegistry.Unauthorized.selector);
        evidence.anchor(project, M1, members[0], ROOT);
        vm.prank(members[1]);
        vm.expectRevert(EvidenceRegistry.Unauthorized.selector);
        evidence.anchor(project, M1, members[0], ROOT);
        vm.prank(resolver);
        vm.expectRevert(EvidenceRegistry.Unauthorized.selector);
        evidence.anchor(project, M1, members[0], ROOT);
    }

    function testOptionalOperatorDisabledAndWrongRegistryConfiguration() public {
        vm.expectRevert(EvidenceRegistry.InvalidConfiguration.selector);
        new EvidenceRegistry(AgreementRegistry(outsider), operator);
        EvidenceRegistry selfOnly = new EvidenceRegistry(registry, address(0));
        activate(ROOT);
        vm.prank(operator);
        vm.expectRevert(EvidenceRegistry.Unauthorized.selector);
        selfOnly.anchor(project, M1, members[0], ROOT);
        vm.prank(members[0]);
        selfOnly.anchor(project, M1, members[0], ROOT);
        require(selfOnly.isAnchored(project, M1, members[0], ROOT));
    }

    function testAnchorsDoNotReleaseFundsOrReplaceSubmission() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        vm.prank(operator);
        evidence.anchor(project, M1, members[0], ROOT);
        vm.prank(operator);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.submit(project, M1, ROOT);
        vm.prank(members[0]);
        escrow.submit(project, M1, ROOT);
        vm.prank(members[0]);
        evidence.anchor(project, M1, members[0], keccak256("supplement"));
        vm.prank(members[0]);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.submit(project, M1, keccak256("supplement"));
        require(tranche(members[0]).submissionRoot == ROOT && escrow.totalOutstanding() == t.budget);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.claim(project, M1, members[0]);
        conservation();
    }

    function testFuzzAnchorScopeCannotBeReplayed(bytes32 milestone, address payee) public {
        activate(ROOT);
        vm.prank(members[0]);
        evidence.anchor(project, M1, members[0], ROOT);
        if (milestone != M1 || payee != members[0]) {
            require(!evidence.isAnchored(project, milestone, payee, ROOT));
        }
    }
}
